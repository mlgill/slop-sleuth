"""Exercise the optional live document in a browser."""

import subprocess
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def test_external_save_updates_review_without_overwriting_an_unsaved_draft(
    tmp_path: Path,
) -> None:
    """The writer can save a file and keep a draft when the disk changes."""
    root = Path(__file__).resolve().parents[1]
    sample = root / "examples/library-workshop"
    path = tmp_path.resolve() / "Workshop.md"
    path.write_bytes((sample / "before.md").read_bytes())
    edited = (sample / "after.md").read_text()
    with subprocess.Popen(
        [sys.executable, str(root / "experiments/font/browser.py"), str(path)],
        stdout=subprocess.PIPE,
        text=True,
    ) as server:
        try:
            assert server.stdout
            url = server.stdout.readline().split()[0]
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                page = browser.new_page()
                page.goto(url)
                editor = page.locator("textarea")
                score = page.locator(".stats strong")
                expect(score).to_contain_text("33/100")
                expect(page.locator("#points")).to_have_text(
                    "Font points (partial) · 9"
                )
                path.write_text(edited)
                expect(editor).to_have_value(edited)
                expect(score).to_contain_text("100/100")
                expect(page.locator("#points")).to_have_text(
                    "Font points (partial) · 0"
                )
                expect(page.locator("summary")).to_contain_text("0 findings")
                editor.fill("My unsaved draft")
                path.write_text("Saved elsewhere")
                expect(page.get_by_text("Load saved version")).to_be_visible()
                expect(editor).to_have_value("My unsaved draft")
                save = page.get_by_role("button", name="Save", exact=True)
                expect(save).to_be_disabled()
                page.get_by_text("Load saved version").click()
                expect(editor).to_have_value("Saved elsewhere")
                editor.fill("My final draft")
                with page.expect_response(
                    lambda r: r.request.method == "POST" and r.url.endswith("/document")
                ) as saved:
                    save.click()
                assert saved.value.ok
                browser.close()
                assert path.read_text() == "My final draft"
        finally:
            server.terminate()
