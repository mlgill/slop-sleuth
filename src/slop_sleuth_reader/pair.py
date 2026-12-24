"""Build and watch private, cross-linked Marked documents."""

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from collections import Counter
from decimal import ROUND_HALF_UP, Decimal
from html import escape
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from slop_guard.annotations import annotate
from slop_guard.rules.presets import PRESET_CHOICES
from slop_sleuth_reader.document import Conflict, open_document

HERE = Path(__file__).parent
STORE = Path.home() / "Library/Application Support/Slop Sleuth Marked/Pairs"


def pandoc(data, fmt, output):
    binary = shutil.which("pandoc")
    if not binary:
        raise ValueError("Install Pandoc for Markdown preview.")
    return subprocess.run(
        [
            binary,
            "--sandbox",
            "-f",
            fmt,
            "-t",
            output,
            "--wrap=none",
            "--syntax-highlighting=none",
        ],
        input=data,
        capture_output=True,
        env={"LC_ALL": "en_US.UTF-8"},
        cwd="/",
        check=True,
    ).stdout


def tokens(text, doc):
    """Map literal leaves to their source offsets and original Pandoc nodes."""
    lines = text.split("\n")
    offsets = [m.start() for m in re.finditer("^", text, re.M)]
    leaves = {}

    def visit(node):
        if isinstance(node, list):
            for item in node:
                visit(item)
        elif isinstance(node, dict):
            kind = node["t"]
            if kind == "Span":
                attrs, children = node["c"]
                if len(children) == 1 and children[0]["t"] in ("Str", "Space"):
                    pos = dict(attrs[2]).get("data-pos")
                    match = re.fullmatch(r"(\d+):(\d+)-(\d+):(\d+)", str(pos))
                    if match:
                        row, col, last, limit = map(int, match.groups())
                        if row == last and "\t" not in lines[row - 1]:
                            a = offsets[row - 1] + col - 1
                            b = offsets[row - 1] + limit - 1
                            leaf = children[0]
                            value = " " if leaf["t"] == "Space" else leaf["c"]
                            if a < b and text[a:b] == value and a not in leaves:
                                leaves[a] = (b, node)
                else:
                    visit(children)
            elif kind in (
                "Div",
                "Para",
                "Plain",
                "Emph",
                "Strong",
                "BulletList",
                "OrderedList",
                "Header",
                "BlockQuote",
                "Table",
            ):
                visit(node["c"])
            # No descent into code, links, raw HTML or unknowns.

    visit(doc["blocks"])
    return leaves


def ranges(text, report, leaves, plain):
    candidates, notes = [], {}
    for i, f in enumerate(report["findings"], 1):
        a, b = f["start"], f["end"]
        if a is None and b is None:
            notes[i] = "No source range"
            continue
        if not (type(a) is type(b) is int and 0 <= a < b <= len(text)):
            raise ValueError("invalid span")
        cursor = a
        if plain:
            cursor = b
        while cursor < b and cursor in leaves:
            cursor = leaves[cursor][0]
        if (
            cursor != b
            or f["span_source"] not in {"explicit", "resolved"}
            or any(a < x["end"] and b > x["start"] for x in report["exclusions"])
        ):
            notes[i] = "Outside safe prose tokens"
        else:
            candidates.append((a, b, i))
    groups = []
    for a, b, i in sorted(candidates):
        if groups and a < groups[-1][1]:
            start, end, ids = groups[-1]
            groups[-1] = start, max(end, b), ids + [i]
        else:
            groups.append((a, b, [i]))
    return groups, notes


def deep_link(target, fragment):
    return escape("x-marked-3://open?file=" + quote(str(target)) + "&id=" + fragment)


MARK_STYLE = """<style>
a.ss-back{color:inherit!important;text-decoration:none!important;border:none!important}
a.ss-back:hover mark,a.ss-back:focus-visible mark,a.ss-back:target mark{outline:3px solid #118978;outline-offset:2px}
mark[data-ref]::after{content:attr(data-ref);font:700 11px system-ui;vertical-align:super;
color:#fff;background:#205449;padding:1px 3px;border-radius:3px;margin-left:2px}
</style>"""

LABELS = {
    "slop_word": "Vague word",
    "slop_phrase": "Stock phrase",
    "cliche_phrase": "Cliché",
    "rhythm": "Sentence rhythm",
    "paragraph_cv": "Paragraph length variation",
    "paragraph_balance": "Paragraph balance",
    "tone": "Tone",
    "contrast_pair": "Contrast",
    "setup_resolution": "Setup and resolution",
    "qualifier_word": "Qualifier",
    "exclamation_density": "Exclamation marks",
}


# Aggregate checks from the pinned reader.js. A missing span alone proves no scope.
WIDE = {
    "bullet_density",
    "blockquote_density",
    "horizontal_rules",
    "paragraph_balance",
    "paragraph_cv",
    "rhythm",
    "exclamation_density",
    "colon_density",
    "em_dash",
    "copula_chain",
    "phrase_reuse",
}


def sections(text, report):
    from slop_sleuth_reader.presentation import blocks

    counts = Counter()
    local = []
    for block in blocks(text, report):
        kind = block["kind"]
        counts[kind] += 1  # Count even the clean blocks we won't display.
        local.append((f"{kind} {counts[kind]}", block, []))
    wide, outside, unknown = [], [], []
    cursor = 0
    items = enumerate(report["findings"], 1)
    for i, f in sorted(
        items, key=lambda pair: (pair[1]["start"] is None, pair[1]["start"])
    ):
        start = f["start"]
        if start is None:
            (wide if f["rule"] in WIDE else unknown).append(i)
            continue
        while cursor < len(local) and local[cursor][1]["end"] <= start:
            cursor += 1
        if cursor < len(local) and local[cursor][1]["start"] <= start:
            local[cursor][2].append(i)
        else:
            outside.append(i)
    return [
        ("Document-wide", None, wide),
        *local,
        ("Other passages", None, outside),
        ("No exact location", None, unknown),
    ]


def summary(title, block):
    label = f"<strong>{escape(title)}</strong>"
    if block is None:
        return label
    words, density = block["word_count"], block["density"]
    # Match the viewer's toFixed(1), including exact half-tenths.
    rate = (
        "Fewer than 20 words"
        if density is None
        else "Per 100 words: "
        + str(Decimal(density).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
    )
    return (
        label + f" · {words} {'word' if words == 1 else 'words'}"
        f" · Penalty points: {block['penalty']} · {rate}"
    )


def panel(caption, target, text, report, groups, notes, revision):
    from slop_guard.config import DEFAULT_HYPERPARAMETERS
    from slop_guard.scoring import band_for_score

    findings = report["findings"]
    words = report["word_count"]
    points = sum(abs(f["penalty"]) for f in findings)
    rate = "—" if words < 20 else f"{100 * points / words:.1f}"
    score = report["score"]
    band = escape(band_for_score(score, DEFAULT_HYPERPARAMETERS))
    if report["skipped"]:
        score, band = "—", "Skipped"
    css = (HERE / "panel.css").read_text()
    parts = [
        f"""<div id="sleuth">
<div class="top"><div><h1>Slop Sleuth</h1><small>{escape(caption)}</small></div>
<div><div class="score">{score}/100</div><span class="band {band}">{band.title()}</span></div></div>
<div class="stats"><div><small>Penalty points</small><strong>{points}</strong></div>
<div><small>Per 100 words</small><strong>{rate}</strong></div>
<div><small>Words</small><strong>{words}</strong></div></div>
<p>Higher scores and fewer points are better.</p>"""
    ]
    if words < 20:
        parts.append("<p>Rate omitted below 20 words.</p>")
    parts.append(f"<h2>{len(findings)} findings · {len(groups)} highlights</h2>")
    if len(groups) + len(notes) < len(findings):
        parts.append("<p>Some findings share a highlight.</p>")
    if report["skipped"]:
        parts.append("<p>Too short to score.</p>")
    elif not findings:
        parts.append("<p>No rules flagged this draft.</p>")
    else:
        if groups:
            parts.append(
                "<p>Choose a mark to jump to the preview. Click the highlight to return.</p>"
            )

    def row(i, n, first):
        anchor = f' id="row-{revision}-{n}"' if first else ""
        f = findings[i - 1]
        a, b = f["start"], f["end"]
        label = escape(
            LABELS[f["rule"]]
            if f["rule"] in LABELS
            else f["rule"].replace("_", " ").capitalize()
        )
        snippet = ""
        if n is None:
            loc = (
                "<small>Draft</small>"
                if a is None and f["rule"] in WIDE
                else "<small>No mark</small>"
            )
        else:
            line = 1 + text.count("\n", 0, a)
            href = deep_link(target, f"sleuth-{revision}-{n}")
            loc = (
                f'<a{anchor} href="{href}" aria-label="Show M{n}, line {line}, {label}">M{n}</a>'
                f"<small>Line {line}</small>"
            )
        if a is not None:
            snippet = f'<span class="quote">{escape(text[a:b])}</span>'
        return (
            f"<tr><td>{loc}</td><td><strong>{label}</strong>{snippet}"
            f"<small>{escape(f['advice'])}</small></td><td>{-f['penalty']}</td></tr>"
        )

    marks = {i: n for n, (_, _, ids) in enumerate(groups, 1) for i in ids}
    anchored = set()
    for title, block, ids in sections(text, report):
        if not ids:
            continue
        parts.append(
            f'<div class="group"><div class="summary">{summary(title, block)}</div>'
            f'<table aria-label="{escape(title)}"><thead><tr>'
            '<th scope="col">Mark</th><th scope="col">Finding</th>'
            '<th scope="col">Pts</th></tr></thead><tbody>'
        )
        for i in ids:
            n = marks.get(i)
            parts.append(row(i, n, n is not None and n not in anchored))
            anchored.add(n)
        parts.append("</tbody></table></div>")
    parts.append(
        '<p class="end">The score is a revision aid. It cannot establish authorship.</p></div>'
    )
    # One continuous HTML block keeps Markdown processors out of the table.
    return (
        "<style>"
        + css.replace("\n", " ")
        + "</style>"
        + "".join(parts)
        .replace("\n", " ")
        .replace("[", "&#91;")
        .replace("]", "&#93;")
        .replace("{", "&#123;")
        .replace("}", "&#125;")
        + "\n"
    )


def destination(raw, image, directory):
    # Never pass arbitrary schemes, network paths, absolute paths or embedded data through.
    if raw.startswith("#") and not image:
        return "#doc-" + quote(unquote(raw[1:]))
    if not raw or raw.startswith(("/", "\\")) or any(ord(c) < 32 for c in raw):
        return None
    try:
        url = urlsplit(raw)
        path = Path(unquote(url.path))
        if (
            url.scheme
            or url.netloc
            or path.is_absolute()
            or ".." in path.parts
            or "\x00" in str(path)
        ):
            return None
        allowed = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif"}
        if not image:
            allowed.update({".md", ".txt", ".pdf"})
        if path.suffix.lower() in allowed:
            target = (directory / path).resolve(strict=True)
            if (
                target.is_relative_to(directory)
                and target.is_file()
                and target.suffix.lower() in allowed
            ):
                return target.as_uri()
    except (OSError, RuntimeError, ValueError):
        pass
    return None


def render(text, doc, leaves, groups, score, directory, revision):
    # Only insert our own HTML, after parsing. Document text is never reinterpreted
    # as Markdown directives, raw HTML, code languages or Marked URL commands.
    chunks = []
    offset = 0
    tags = {}
    for n, (a, b, _) in enumerate(groups, 1):
        href = deep_link(score, f"row-{revision}-{n}")
        tag = (
            f'<a id="sleuth-{revision}-{n}" class="ss-back" href="{href}" title="Show M{n} in the score table">'
            f'<mark data-ref="M{n}" style="background:#ffe7aa!important;color:#352300!important;'
            'border-bottom:2px solid #905215">'
        )
        if doc is None:
            chunks.extend(
                (escape(text[offset:a]), tag, escape(text[a:b]), "</mark></a>")
            )
            offset = b
            continue
        while a < b:
            end, leaf = leaves[a]
            tags[id(leaf)] = (tag, "</mark></a>" if end == b else "")
            tag = ""
            a = end

    def clean(value):
        if isinstance(value, list):
            result = []
            for item in value:
                if isinstance(item, dict) and item["t"] in {"Div", "Span"}:
                    opening, closing = tags[id(item)] if id(item) in tags else ("", "")
                    if opening:
                        result.append({"t": "RawInline", "c": ["html", opening]})
                    result.extend(clean(item["c"][1]))
                    if closing:
                        result.append({"t": "RawInline", "c": ["html", closing]})
                else:
                    result.append(clean(item))
            return result
        if not isinstance(value, dict) or "c" not in value:
            return value
        t, c = value["t"], value["c"]
        empty = ["", [], []]
        if t in ("Link", "Image"):
            _, label, (raw, title) = c
            dest = destination(raw, t == "Image", directory)
            if dest is None:
                # Keep human-readable web destinations on hover, without a fetchable URL.
                hint = (
                    raw
                    if raw.lower().startswith(("https://", "http://"))
                    else "Link disabled"
                )
                return {"t": "Span", "c": [["", [], [["title", hint]]], clean(label)]}
            return {"t": t, "c": [empty, clean(label), [dest, title]]}
        if t in ("RawInline", "RawBlock", "CodeBlock", "Code", "Math"):
            kind = "CodeBlock" if t in ("CodeBlock", "RawBlock") else "Code"
            return {"t": kind, "c": [empty, c[1]]}
        if t == "Header":
            c[1] = ["doc-" + c[1][0], [], []]
        if t == "Table":
            c[0] = empty
        return {"t": t, "c": clean(c)}

    if doc is None:
        chunks.append(escape(text[offset:]))
        html = '<div style="white-space:pre-wrap">' + "".join(chunks) + "</div>"
    else:
        doc["meta"] = {}
        doc["blocks"] = clean(doc["blocks"])
        html = pandoc(json.dumps(doc).encode(), "json", "html5").decode()
    # A single raw block prevents Marked includes on source lines, even inside code.
    html = html.replace("\n", "&#10;").replace("\r", "&#13;")
    html = (
        html.replace("[", "&#91;")
        .replace("]", "&#93;")
        .replace("{", "&#123;")
        .replace("}", "&#125;")
    )
    return "<div>" + html + "</div>\n\n" + (MARK_STYLE + "\n" if groups else "")


def files(key):
    folder = STORE / key
    return [folder / f"Sleuth {kind} {key}.md" for kind in ("Preview", "Score")]


def private_store():
    for folder in [STORE.parent, STORE]:
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        info = folder.lstat()
        if (
            not stat.S_ISDIR(info.st_mode)
            or info.st_uid != os.getuid()
            or info.st_mode & 0o077
        ):
            raise ValueError("Pair storage must be a private directory.")


def generate(source, path, data, preset, key, initial):
    text = data.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    if "\x00" in text:
        raise ValueError("Choose UTF-8 Markdown.")
    report = annotate(text, preset=preset)
    if (
        report["schema_version"] != "1.0"
        or report["offset_unit"] != "unicode_codepoint"
        or report["text_sha256"] != hashlib.sha256(text.encode()).hexdigest()
        or report["preset"] != preset
    ):
        raise ValueError("Unexpected local analyzer output.")
    plain = path.suffix.lower() == ".txt"
    doc = None if plain else json.loads(pandoc(text.encode(), "gfm+sourcepos", "json"))
    leaves = {} if plain else tokens(text, doc)
    groups, notes = ranges(text, report, leaves, plain)
    # A mark number can identify different passages across saves. Include the
    # content and grouping so neither side can resolve a stale number.
    revision = hashlib.sha256(
        json.dumps([report["text_sha256"], preset, groups]).encode()
    ).hexdigest()[:32]
    preview, score = files(key)
    profile = (
        "All rules"
        if preset == "all"
        else preset.replace("-", " ").replace("_", " ").capitalize()
    )
    caption = " ".join(path.name.split()) + " · " + profile
    bodies = (
        render(text, doc, leaves, groups, score, path.parent.resolve(), revision),
        panel(caption, preview, text, report, groups, notes, revision),
    )
    private_store()
    with tempfile.TemporaryDirectory(dir=STORE, prefix=".building-") as tmp:
        for target, body in zip((preview, score), bodies):
            with (Path(tmp) / target.name).open("x", encoding="utf-8") as out:
                out.write(body)
        try:
            unchanged = source.read().text == data
        except (FileNotFoundError, ValueError):
            unchanged = False
        if not unchanged:
            raise Conflict("Save in progress. Retry after saving.")
        if initial:
            if preview.parent.exists():
                raise FileExistsError()
            Path(tmp).rename(preview.parent)
        else:
            paths = checked_pair(key, removing=False)
            # Each replacement is atomic. The two-file change is not.
            for target in paths:
                os.replace(Path(tmp) / target.name, target)


def checked_pair(key, *, removing: bool):
    if not re.fullmatch("[0-9a-f]{16}", key):
        raise ValueError("Use the 16-character pair ID printed on launch.")
    private_store()
    paths = files(key)
    folder = STORE / key
    info = folder.lstat()
    if (
        not stat.S_ISDIR(info.st_mode)
        or info.st_uid != os.getuid()
        or info.st_mode & 0o077
        or (removing and set(folder.iterdir()) != set(paths))
    ):
        raise ValueError("Unexpected pair contents. Nothing removed.")
    for path in paths:
        info = path.lstat()
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_nlink != 1
            or info.st_uid != os.getuid()
        ):
            raise ValueError("Unexpected file. Nothing removed.")
    return paths


def remove_pair(key):
    for path in checked_pair(key, removing=True):
        path.unlink()
    (STORE / key).rmdir()


def show(key):
    """Ask Launch Services to open both files in a single request."""
    subprocess.run(["/usr/bin/open", "-a", "Marked", *files(key)], check=True)
    print("If needed, drag Preview left and Score right.", file=sys.stderr)


def watch(source, path, data, preset, key, parent):
    print("Watching. Control-C stops watching.", file=sys.stderr, flush=True)
    while parent is None or os.getppid() == parent:
        time.sleep(1)
        try:
            candidate = source.read().text
            if candidate == data:
                continue
            time.sleep(1)
            if source.read().text != candidate:
                continue
        except (FileNotFoundError, Conflict, ValueError):
            continue
        try:
            generate(source, path, candidate, preset, key, initial=False)
        except Conflict:
            continue
        data = candidate
        print(f"Updated on disk  {key}", flush=True)


def run() -> None:
    """Handle one explicit session, cleanup, or local app installation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", nargs="?", type=Path)
    parser.add_argument(
        "--profile",
        choices=PRESET_CHOICES,
        default="all",
        help="Scoring profile (default: all)",
    )
    parser.add_argument(
        "--build", action="store_true", help="Generate without opening Marked"
    )
    parser.add_argument("--parent", type=int, help=argparse.SUPPRESS)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--watch", action="store_true", help="Update the same two files on save"
    )
    mode.add_argument("--clean", metavar="ID", help="Remove a pair after closing it")
    mode.add_argument(
        "--install-app",
        action="store_true",
        help="Compile a local drag-and-drop app in ~/Applications",
    )
    args = parser.parse_args()
    if args.clean is not None or args.install_app:
        if args.document is not None or args.build:
            parser.error("Use cleanup or installation on its own.")
        if args.install_app:
            from .launcher import install

            install()
        else:
            remove_pair(args.clean)
        return
    path = args.document
    if path is None or path.suffix.lower() not in {".md", ".txt"}:
        parser.error("Choose a UTF-8 .md or .txt file.")
    if not args.build and sys.platform != "darwin":
        parser.error("Opening Marked requires macOS.")
    with open_document(path, edit=False) as source:
        data = source.read().text
        key = secrets.token_hex(8)
        generate(source, path, data, args.profile, key, initial=True)
        print(key, flush=True)
        if not args.build:
            show(key)
        if args.watch:
            watch(source, path, data, args.profile, key, args.parent)


def main() -> None:
    """Keep draft text out of diagnostics."""
    os.umask(0o077)
    try:
        run()
    except (EOFError, KeyboardInterrupt):
        print("Stopped.")
    except UnicodeError:
        sys.exit("Choose a UTF-8 file.")
    except Conflict:
        sys.exit("File changed. Retry after saving.")
    except ValueError as error:
        sys.exit(str(error))
    except (OSError, subprocess.CalledProcessError):
        sys.exit(
            "Stopped. Check the file, pair folder, Pandoc and Marked. Close the pair and relaunch."
        )


if __name__ == "__main__":
    main()
