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
    path = tmp_path.resolve() / "Shared" / "Workshop.md"
    path.parent.mkdir()
    path.write_bytes((sample / "before.md").read_bytes())
    path.parent.chmod(0o770)
    path.chmod(0o660)
    link = path.with_name("Selected.md")
    link.symlink_to(path)
    tmp_path.chmod(0o310)  # A known path can be opened without listing its parent.
    edited = (sample / "after.md").read_text()
    with subprocess.Popen(
        [sys.executable, "-m", "slop_sleuth_reader.font.browser", str(link)],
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
                expect(page.locator("#points")).to_have_text("Font penalty points · 9")
                article = page.locator("article")
                expect(article.locator("h1")).to_have_text(
                    "The night the library stayed open"
                )
                expect(editor).to_be_hidden()
                page.evaluate("document.fonts.ready")
                phrase = article.locator("p").first
                point = phrase.evaluate("""p => {
                    const r = new Range(), i = p.firstChild.data.indexOf('order');
                    r.setStart(p.firstChild, i);
                    r.setEnd(p.firstChild, i + 5);
                    const box = r.getBoundingClientRect();
                    return [box.left + 3, box.top + 3];
                }""")
                tip = page.get_by_role("tooltip")
                page.mouse.move(*point)
                expect(tip).to_be_visible()
                expect(tip).to_have_text("verbose phrase (-2)")
                page.select_option("#scoring", "Casual")
                expect(score).to_contain_text("42/100")
                expect(tip).to_be_hidden()
                page.mouse.move(point[0] + 1, point[1])
                expect(tip).to_have_text("verbose phrase (-1)")
                page.mouse.move(phrase.bounding_box()["x"] + 3, point[1])
                expect(tip).to_be_hidden()
                page.locator("#points").focus()
                expect(tip).to_contain_text("weighted by the selected scoring profile")
                score.focus()
                expect(tip).to_contain_text("Higher is better")
                page.keyboard.press("Escape")
                expect(tip).to_be_hidden()
                page.locator("summary").click()
                rows = page.locator("details li")

                def listed(term):
                    return rows.filter(has_text=term).evaluate(
                        "li => li.getBoundingClientRect().width > 1"
                    )

                assert not listed("· unlock") and not listed("· in order to")
                page.select_option("#font", "ss01")
                assert listed("· in order to") and not listed("· robust")
                page.select_option("#font", "ss02")
                assert listed("· robust") and not listed("· in order to")
                expect(page.locator("summary")).to_contain_text("5 findings")
                expect(score).to_contain_text("42/100")
                page.select_option("#scoring", "Baseline")
                path.write_text(edited)
                expect(article).to_contain_text("downstairs to lock")
                expect(editor).to_have_value(edited)
                expect(score).to_contain_text("100/100")
                expect(page.locator("#points")).to_have_text("Font penalty points · 0")
                expect(page.locator("summary")).to_contain_text("0 findings")
                page.get_by_role("button", name="Edit").click()
                editor.fill("My unsaved draft")
                path.write_text("Saved elsewhere")
                expect(page.get_by_text("Load saved version")).to_be_visible()
                expect(editor).to_have_value("My unsaved draft")
                save = page.get_by_role("button", name="Save", exact=True)
                expect(save).to_be_disabled()
                page.get_by_text("Load saved version").click()
                expect(editor).to_have_value("Saved elsewhere")
                draft = (
                    "# Notes\n\n- One\n- Two\n\n> A quote\n\n| A | B |\n|---|---|\n| 1 | 2 |\n\n"
                    "<script>alert(1)</script>\n\n![image](https://example.invalid/a)"
                )
                editor.fill(draft)
                with page.expect_response(
                    lambda r: r.request.method == "POST" and r.url.endswith("/document")
                ) as saved:
                    save.click()
                assert saved.value.ok
                expect(article.locator("li")).to_have_count(2)
                expect(article.locator("blockquote")).to_contain_text("A quote")
                expect(article.locator("td")).to_have_count(2)
                expect(article.locator("script,img")).to_have_count(0)
                expect(editor).to_be_hidden()
                assert link.is_symlink() and path.stat().st_mode & 0o777 == 0o660
                other = path.with_name("Second.md")
                other.hardlink_to(path)
                edit = page.get_by_role("button", name="Edit", exact=True)
                expect(edit).to_be_disabled()
                expect(article.locator("blockquote")).to_contain_text("A quote")
                assert other.samefile(path)
                other.unlink()
                expect(edit).to_be_enabled()
                assert path.read_text() == draft
                # A long appendix used to save but leave preview and scoring unavailable.
                draft += "\n\n" + "".join(
                    f"Field note {i} records the morning temperature at station {i}.\n\n"
                    for i in range(1700)
                )
                path.write_text(draft)
                expect(article.locator("p").last).to_contain_text("station 1699")
                expect(score).to_contain_text("/100")
                path.chmod(0o440)
                expect(edit).to_be_disabled()
                browser.close()
                assert path.read_text() == draft
        finally:
            tmp_path.chmod(0o700)
            server.terminate()
