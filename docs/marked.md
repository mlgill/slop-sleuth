# Live controls in Marked

Follow [Marked on Mac](https://github.com/mlgill/slop-sleuth#marked-on-mac) to set up the live preview. To try it on a disposable draft, run this command from the repository root.

```sh
cp -n examples/library-workshop/before.md "$HOME/Workshop.md"
```

Open the copy in Marked and choose Preview → Enable Custom Rule → Slop Sleuth.

Select Default, Quality or All for underlines and set the scoring profile independently. The panel reports the source word count because Marked’s footer can include generated preview content.

When a finding maps to an underlined phrase, hover over it to see the rule and penalty. Findings shows the totals, paragraph summaries and any details that cannot appear on hover.

For drafts longer than five paragraphs, Findings starts collapsed. Ordinary saves keep your selections, though a full reload can reset them. Expanded groups track block type and number, so inserting a paragraph can shift which ones stay open.

With Casual selected, the workshop scores 42/100. Replace “robust” with “sturdy” and save to see 54/100. Undo and save to return to 42/100.
