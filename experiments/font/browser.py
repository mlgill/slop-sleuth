# /// script
# requires-python = ">=3.11"
# dependencies = ["slop-sleuth"]
# [tool.uv.sources]
# slop-sleuth = { path = "../..", editable = true }
# ///
"""Serve editable examples with independent font and scoring controls."""

import json
import os
from dataclasses import replace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from slop_sleuth import analyze_text
from slop_sleuth.rules.passage.substantial_prose_style import SubstantialProseStyleRule
from slop_sleuth.rules.pipeline import Pipeline
from slop_sleuth.rules.presets import load_preset
from slop_sleuth.rules.prose import ProsePipeline

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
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


class Demo(BaseHTTPRequestHandler):
    """Serve only local demo assets and score plain text in memory."""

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

    def do_POST(self) -> None:
        """Analyze the entire draft with the selected scoring pipeline."""
        if (
            self.headers.get("Host") != HOST
            or self.headers.get("Origin") != f"http://{HOST}"
        ):
            self.send_error(403)
            return
        choice = self.path.removeprefix("/score/")
        if not self.path.startswith("/score/") or choice not in PIPELINES:
            self.send_error(404)
            return
        try:
            size = int(self.headers["Content-Length"])
            if not 0 <= size <= 100_000:
                self.send_error(413)
                return
            text = self.rfile.read(size).decode()
        except (ValueError, TypeError):
            self.send_error(400)
            return
        report = analyze_text(text, pipeline=PIPELINES[choice])
        self.reply("application/json", json.dumps(report).encode())


if __name__ == "__main__":
    with ThreadingHTTPServer(ADDRESS, Demo) as server:
        print(f"http://{HOST}/  PID {os.getpid()}", flush=True)
        server.serve_forever()
