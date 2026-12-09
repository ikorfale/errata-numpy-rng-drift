#!/bin/bash
# For each numpy release, find a python with a binary wheel, install, run probe.py; one JSON line per (version, python).
cd "$(dirname "$0")"
UV=~/venv/bin/uv
OUT=data/results.jsonl
VERS="$*"
for v in $VERS; do
  done_one=0
  for py in 3.12 3.10 3.8; do
    if [ $done_one = 1 ] && [ "${OVERLAP:-}" != 1 ]; then break; fi
    env=data/envs/np$v-py$py
    if [ ! -x $env/bin/python ]; then
      $UV venv -q -p $py $env >/dev/null 2>&1 || continue
      if ! $UV pip install -q -p $env/bin/python --only-binary :all: "numpy==$v" >/dev/null 2>&1; then rm -rf $env; continue; fi
    fi
    $env/bin/python -I probe.py >> $OUT && echo >> $OUT && done_one=1
    rm -rf $env
  done
  [ $done_one = 0 ] && echo "{\"numpy\": \"$v\", \"skip\": \"no wheel\"}" >> $OUT
done
echo DONE
