#!/usr/bin/env bash
# Runs the whole pipeline on your Hadoop cluster (inside WSL Ubuntu):
#   1) uploads orders.csv to HDFS
#   2) runs one Hadoop Streaming MapReduce job per analysis
#   3) copies the results from HDFS to ./results for the dashboard
#
# Prerequisite:  start-dfs.sh and start-yarn.sh are running (check with `jps`).
# Usage:         bash run_hadoop.sh
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HADOOP_HOME="${HADOOP_HOME:-$HOME/hadoop}"
STREAMING_JAR="$(ls "$HADOOP_HOME"/share/hadoop/tools/lib/hadoop-streaming-*.jar | head -n 1)"

HDFS_BASE="/user/$(whoami)/ecommerce"
HDFS_IN="$HDFS_BASE/input"
HDFS_OUT="$HDFS_BASE/output"
DIMENSIONS=(product category customer city payment month)

if [ ! -f "$PROJECT_DIR/data/orders.csv" ]; then
  echo ">> orders.csv not found, generating it..."
  python3 "$PROJECT_DIR/data/generate_data.py"
fi

echo ">> [1/3] Uploading dataset to HDFS: $HDFS_IN"
hdfs dfs -mkdir -p "$HDFS_IN"
hdfs dfs -put -f "$PROJECT_DIR/data/orders.csv" "$HDFS_IN/orders.csv"
hdfs dfs -ls "$HDFS_IN"

echo ">> [2/3] Running MapReduce jobs"
mkdir -p "$PROJECT_DIR/results"
for DIM in "${DIMENSIONS[@]}"; do
  echo "---- job: $DIM ----"
  hdfs dfs -rm -r -f "$HDFS_OUT/$DIM" >/dev/null 2>&1 || true
  hadoop jar "$STREAMING_JAR" \
    -D mapreduce.job.name="ecommerce-$DIM" \
    -D mapreduce.job.reduces=1 \
    -files "$PROJECT_DIR/mapreduce/mapper.py,$PROJECT_DIR/mapreduce/reducer.py" \
    -mapper  "python3 mapper.py $DIM" \
    -combiner "python3 reducer.py" \
    -reducer "python3 reducer.py" \
    -input   "$HDFS_IN/orders.csv" \
    -output  "$HDFS_OUT/$DIM"
done

echo ">> [3/3] Copying results from HDFS to $PROJECT_DIR/results"
for DIM in "${DIMENSIONS[@]}"; do
  hdfs dfs -getmerge "$HDFS_OUT/$DIM" "$PROJECT_DIR/results/$DIM.tsv"
done

echo
echo "Done. Result files:"
ls -l "$PROJECT_DIR/results"
echo
echo "Next: streamlit run dashboard/app.py"
