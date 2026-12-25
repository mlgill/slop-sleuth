#!/bin/sh
set -eu
scratch=$(mktemp -d)
echo "Working in $scratch"
export PYTHONHASHSEED=0
curl -q -fsSL --max-filesize 112513250 \
  https://huggingface.co/datasets/PleIAs/US-PD-Newspapers/resolve/39dc0a2a0113609fdcc2f865a25a6d8bafd1f5e6/ak_albatross_ver01.parquet -o "$scratch/paper.parquet"
uv run --python 3.10.15 benchmark/extract.py "$scratch/paper.parquet" "$scratch/rows.json"
uv sync --locked --extra viz --group viewer-test
for mode in sleuth viewer; do
    uv run --no-sync python benchmark/edits/measure.py "$mode" "$scratch/rows.json" > "$scratch/$mode.json"
done
uv run --no-sync playwright install chromium --only-shell
uv run --no-sync python benchmark/edits/browser.py > "$scratch/browser.json"
