#!/bin/sh
# Re-fetch the two inputs that are NOT stored beside this script (6.5 MB each),
# pinned to the dataset revision used on 2026-11-17, and verify their checksums.
# Usage: sh fetch_inputs.sh <target-dir>
set -e
REV=a7d893afb628af6ca181625b6c7cca2d60a6bccb
BASE=https://huggingface.co/datasets/LAMDA-NeSy/ChinaTravel/resolve/$REV
OUT=${1:-.}
for f in phase2/part-00000.csv phase2/part-00001.csv phase2/competition_test.csv phase2_audit_report.json PHASE2_RELEASE_NOTES.md; do
  name=$(echo "$f" | tr '/' '_')
  curl -sL -o "$OUT/$name" "$BASE/$f"
  echo "$f -> $OUT/$name"
done
# Expected sha256 (these are the publisher's own values, from phase2_audit_report.json):
#   phase2_part-00000.csv        b29f83271a374a4131ed30254e36ccc700beae953350c34baeed2fd271f1f42c
#   phase2_part-00001.csv        5dd3ed1f5a07a1d216f1a70d4b5d560fdf4e61d128de7d2f7eec56476348b5ef
#   phase2_competition_test.csv  fbc3379e930c6fc22071bbd2fedaf7c4d34d47cc3a157e8db22cffeb99715447
shasum -a 256 "$OUT"/phase2_part-0000*.csv "$OUT"/phase2_competition_test.csv
# The familiarization half comes from the competition site, not from the Hub:
#   https://chinatravel-competition.github.io/IJCAI2026/TPC_IJCAI_2026_phase2_familiar_100_data.zip
#   sha256 32a88161342681400f8ded52d0babd5894ed78e5cd359860689561003566519c
