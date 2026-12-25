"""Serve editable examples with independent font and scoring controls."""

import argparse
import json
import os
import secrets
import shutil
import subprocess
from contextlib import nullcontext
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from slop_sleuth import analyze_text
from slop_sleuth.models import ViolationPayload
from slop_sleuth.rules.passage.substantial_prose_style import SubstantialProseStyleRule
from slop_sleuth.rules.pipeline import Pipeline
from slop_sleuth.rules.presets import load_preset
from slop_sleuth.rules.prose import ProsePipeline
from slop_sleuth_reader.document import Conflict, Document, open_document

from .findings import WIDE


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
        ],
        input=data,
        capture_output=True,
        env={"LC_ALL": "en_US.UTF-8"},
        cwd="/",
        check=True,
    ).stdout


HERE = Path(__file__).resolve().parent
ROOT = HERE if (HERE / "examples").is_dir() else HERE.parents[2]
ADDRESS = ("127.0.0.1", 48739)
HOST = f"{ADDRESS[0]}:{ADDRESS[1]}"
AUDIENCES = {
    "Casual": "casual",
    "Professional": "professional-email",
    "Leadership": "leadership-update",
}


def scoring_pipeline(choice: str) -> Pipeline:
    """Build a fresh, ordered inventory without mutating any packaged preset.

    Args:
        choice: Baseline or one of the three audience labels.

    Returns:
        Original rules plus stock phrases, with audience settings applied by rule class.
    """
    # Five different detector classes share the display name "structural".
    rules = {type(rule): rule for rule in load_preset("all").rules}
    if choice == "Baseline":
        stock = next(
            rule
            for rule in load_preset("professional-email").rules
            if isinstance(rule, SubstantialProseStyleRule)
        )
        shared = [c for c in stock.config.semantic_criteria if c["key"] != "audience"]
        rules[type(stock)] = SubstantialProseStyleRule(
            replace(stock.config, penalty=-2, semantic_criteria=shared)
        )
        return Pipeline(list(rules.values()))

    overrides = load_preset(AUDIENCES[choice])
    rules.update((type(rule), rule) for rule in overrides.rules)
    return ProsePipeline(list(rules.values()))


PIPELINES = {key: scoring_pipeline(key) for key in ("Baseline", *AUDIENCES)}
FILES = {
    "/": ("text/html; charset=utf-8", HERE / "browser.html"),
    "/weighted.ttf": ("font/ttf", HERE / "SlopSleuthWeighted.ttf"),
    "/OFL.txt": ("text/plain", HERE / "OFL.txt"),
    "/credits": ("text/plain; charset=utf-8", ROOT / "THIRD_PARTY_NOTICES.md"),
    "/LICENSE": ("text/plain", ROOT / "LICENSE"),
}


def mark_features(text: str, hit: ViolationPayload) -> list[str]:
    """Return marking features that encode this exact local finding."""
    from .profiles import FEATURES

    start, end = hit["start"], hit["end"]
    if hit["rule"] in WIDE or start is None or end is None:
        return []
    if text[start:end].casefold() != hit["match"].casefold():
        return []
    term = text[start:end].lower()
    family = hit["rule"]
    if family == "ai_disclosure" and term in FEATURES["ss03"]["disclosures"]:
        family = "disclosures"
    if family == "tone" and term in FEATURES["ss03"]["openers"]:
        if text[max(0, start - 2) : start] not in (". ", "? ", "! ") or text[
            end : end + 1
        ] not in (",", "!", " "):
            return []
        family = "openers"
    marks = [
        tag
        for tag, rules in FEATURES.items()
        if family in rules and term in rules[family]
    ]
    return marks


class Demo(BaseHTTPRequestHandler):
    """Serve only local demo assets and score plain text in memory."""

    document: Document | None = None
    token = secrets.token_urlsafe(24)

    def reply(self, kind: str, data: bytes) -> None:
        """Write an uncached response to the browser."""
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        """Return an allowlisted asset or the two unmodified Markdown files."""
        if self.headers.get("Host") != HOST:
            self.send_error(403)
        elif self.path == "/document":
            self.file_request(False)
        elif self.path == "/samples":
            samples = [
                [
                    (ROOT / "examples" / folder / name).read_text()
                    for name in ("before.md", "after.md")
                ]
                for folder in ("library-workshop", "collaboration")
            ]
            self.reply("application/json", json.dumps(samples).encode())
        elif self.path in FILES:
            kind, path = FILES[self.path]
            self.reply(kind, path.read_bytes())
        else:
            self.send_error(404)

    def read_text(self) -> str:
        """Read one complete UTF-8 body without allocating the advertised length."""
        lengths = self.headers.get_all("Content-Length")
        if not lengths or len(lengths) != 1 or "Transfer-Encoding" in self.headers:
            raise ValueError
        length = lengths[0]
        if not length.isascii() or not length.isdecimal():
            raise ValueError
        remaining = int(length)
        data = bytearray()
        while remaining:
            chunk = self.rfile.read(min(remaining, 65536))
            if not chunk:
                raise ValueError
            data.extend(chunk)
            remaining -= len(chunk)
        return data.decode()

    def file_request(self, save: bool) -> None:
        """Read or explicitly save the single document opened on the command line."""
        doc = self.document
        if doc is None or self.headers.get("X-Sleuth") != self.token:
            self.send_error(403)
            return
        if save:
            try:
                text = self.read_text()
            except ValueError:
                self.send_error(400)
                return
        try:
            snapshot = doc.save(self.headers["If-Match"], text) if save else doc.read()
        except (OSError, TypeError, ValueError, Conflict):
            self.send_error(409)
            return
        self.reply(
            "application/json",
            json.dumps(
                {
                    "name": doc.name,
                    "revision": snapshot.revision,
                    "text": snapshot.text.replace("\r\n", "\n").replace("\r", "\n"),
                    "readOnly": snapshot.read_only,
                    "editable": snapshot.can_replace and snapshot.newline is not None,
                }
            ).encode(),
        )

    def do_POST(self) -> None:
        """Analyze the entire draft with the selected scoring pipeline."""
        if (
            self.headers.get("Host") != HOST
            or self.headers.get("Origin") != f"http://{HOST}"
        ):
            self.send_error(403)
            return
        if self.path == "/document":
            self.file_request(True)
            return
        choice = self.path.removeprefix("/score/")
        if self.path != "/preview" and (
            not self.path.startswith("/score/") or choice not in PIPELINES
        ):
            self.send_error(404)
            return
        try:
            text = self.read_text()
        except ValueError:
            self.send_error(400)
            return
        if self.path == "/preview":
            try:
                html = pandoc(text.encode(), "gfm-raw_html+sourcepos", "html5")
            except (ValueError, subprocess.CalledProcessError):
                self.send_error(503)
                return
            self.reply("text/plain; charset=utf-8", html)
            return
        report = analyze_text(text, pipeline=PIPELINES[choice])
        # Browser ranges use UTF-16 offsets. Keep document-wide advice in Findings.
        hover = []
        for index, hit in enumerate(report["violations"]):
            marks = mark_features(text, hit)
            if not marks:
                continue
            hover.append(
                {
                    "index": index,
                    "marks": marks,
                    "start": len(text[: hit["start"]].encode("utf-16-le")) // 2,
                    "end": len(text[: hit["end"]].encode("utf-16-le")) // 2,
                    "label": f"{hit['rule'].replace('_', ' ')} ({hit['penalty']})",
                }
            )
        self.reply("application/json", json.dumps({**report, "hover": hover}).encode())


def main() -> None:
    global HOST
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", nargs="?", type=Path)
    path = parser.parse_args().document
    fragment = f"#{Demo.token}" if path else ""
    with open_document(path, edit=True, limit=None) if path else nullcontext() as doc:
        Demo.document = doc
        with ThreadingHTTPServer((ADDRESS[0], 0) if path else ADDRESS, Demo) as server:
            HOST = f"{ADDRESS[0]}:{server.server_port}"
            print(f"http://{HOST}/{fragment}  PID {os.getpid()}", flush=True)
            server.serve_forever()


if __name__ == "__main__":
    main()
