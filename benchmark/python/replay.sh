#!/bin/sh
set -eu
scratch=$(mktemp -d)
echo "Working in $scratch"
export PYTHONHASHSEED=0
curl -q -fsSL --max-filesize 112513250 \
    https://huggingface.co/datasets/PleIAs/US-PD-Newspapers/resolve/39dc0a2a0113609fdcc2f865a25a6d8bafd1f5e6/ak_albatross_ver01.parquet \
    -o "$scratch/paper.parquet"
uv run --python 3.10.15 benchmark/extract.py "$scratch/paper.parquet" "$scratch/rows.json"
uv sync --locked
uv run --no-sync python benchmark/python/measure.py "$scratch/rows.json" scores > "$scratch/sleuth.csv"
cmp benchmark/python/results/sleuth.csv "$scratch/sleuth.csv"
for round in 1 2 3 4; do
    uv run --no-sync python benchmark/python/measure.py "$scratch/rows.json" time > "$scratch/sleuth-$round.csv"
done
uv run --no-sync python benchmark/python/rule_times.py "$scratch/rows.json" > "$scratch/rules.csv"
