#!/usr/bin/env bash
# Simulates Hadoop Streaming on plain Linux using pipes:
#     cat input | mapper | sort (= shuffle) | reducer
# Writes to ./results_local (NOT ./results, which is reserved for real Hadoop output).
# View it with:  RESULTS_DIR=results_local streamlit run dashboard/app.py
# Use it to test the mapper/reducer code or the dashboard WITHOUT starting Hadoop.
# For your demonstration and report, use run_hadoop.sh (real Hadoop).
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="${1:-$PROJECT_DIR/results_local}"
mkdir -p "$OUT"

[ -f "$PROJECT_DIR/data/orders.csv" ] || python3 "$PROJECT_DIR/data/generate_data.py"

for DIM in product category customer city payment month; do
  cat "$PROJECT_DIR/data/orders.csv" \
    | python3 "$PROJECT_DIR/mapreduce/mapper.py" "$DIM" \
    | LC_ALL=C sort -k1,1 \
    | python3 "$PROJECT_DIR/mapreduce/reducer.py" \
    > "$OUT/$DIM.tsv"
  echo "wrote $OUT/$DIM.tsv ($(wc -l < "$OUT/$DIM.tsv") keys)"
done
