# Live controls in Marked

Follow [Marked on Mac](../../README.md#marked-on-mac) to set up the live preview. To try it on a disposable draft, run this command from the repository root.

```sh
cp -n examples/library-workshop/before.md "$HOME/Workshop.sleuth.md"
```

Open the copy in Marked and choose **Preview → Enable Custom Rule → Slop Sleuth**. Install a standalone font only if you want to use it in another app.

Select **Default**, **Quality** or **All** for underlines. The scoring profile controls the full engine independently. The panel reports the source word count. Marked’s footer can include generated preview content.

Hover over an underlined phrase to see its finding and penalty. Findings keeps the totals, paragraph summaries and any details that cannot be shown on the text. The penalty total comes from the scoring profile.

Findings start collapsed above five paragraphs. Open a group to inspect its findings. Each preview remembers your choices on ordinary saves. A full reload can reset them. Group choices follow the block type and number, so inserting a paragraph can shift them.

With **Casual** selected, the workshop scores 42/100. Replace “robust” with “sturdy” and save to see 54/100. Undo and save to return to 42/100.
