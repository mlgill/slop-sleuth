"""Check that saved text stays literal and duplicate phrases stay navigable."""

import os
import re
import signal
import subprocess
from pathlib import Path
from urllib.parse import quote

from playwright.sync_api import sync_playwright


def test_save_retargets_both_marks_without_changing_the_original(
    tmp_path: Path,
) -> None:
    """Two identical phrases should return to their own rows after renumbering."""
    home = tmp_path.resolve()
    draft = home / "Étagère sud.txt"
    original = "# <img src=x>\n\nNorth recorded a paradigm shift.\n\nSouth recorded a paradigm shift.\n"
    draft.write_text(original)
    env = dict(os.environ, HOME=str(home))
    with subprocess.Popen(
        ["slop-sleuth-pair", "--build", "--watch", draft],
        env=env,
        stdout=subprocess.PIPE,
        text=True,
    ) as process:
        try:
            assert process.stdout
            key = process.stdout.readline().strip()
            assert re.fullmatch("[0-9a-f]{16}", key)
            folder = home / "Library/Application Support/Slop Sleuth Marked/Pairs" / key
            preview, score = [
                folder / f"Sleuth {kind} {key}.md" for kind in ("Preview", "Score")
            ]
            seen: set[str] = set()
            for text in (original, "A robust, seamless solution.\n\n" + original):
                if seen:
                    replacement = home / "saving"
                    replacement.write_text(text)
                    replacement.replace(draft)
                    assert process.stdout.readline().strip().endswith(key)
                assert draft.read_text() == text
                assert set(folder.iterdir()) == {preview, score}
                page, rows = preview.read_text(), score.read_text()
                assert "# &lt;img src=x&gt;" in page
                for label in ("North", "South"):
                    mark = re.search(
                        label
                        + r' recorded a <a id="(sleuth-[^"]+)" [^>]*href="([^"]+)"[^>]*><mark [^>]*>paradigm shift</mark>',
                        page,
                    )
                    assert mark
                    destination, backlink = mark.groups()
                    assert destination not in seen
                    seen.add(destination)
                    row = destination.replace("sleuth-", "row-")
                    assert (
                        backlink
                        == f"x-marked-3://open?file={quote(str(score))}&amp;id={row}"
                    )
                    assert (
                        f'id="{row}" href="x-marked-3://open?file={quote(str(preview))}&amp;id={destination}"'
                        in rows
                    )
        finally:
            if process.poll() is None:
                process.send_signal(signal.SIGINT)
    # Flattened CSS used to run each mark into its line number.
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        panel = browser.new_page()
        panel.set_content(rows)
        assert panel.locator("td a").first.evaluate(
            "a => a.getBoundingClientRect().bottom <= a.nextElementSibling.getBoundingClientRect().top"
        )
        browser.close()
    subprocess.run(["slop-sleuth-pair", "--clean", key], env=env, check=True)
    assert not folder.exists() and draft.read_text() == text
