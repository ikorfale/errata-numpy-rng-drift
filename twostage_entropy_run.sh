#!/bin/bash
cd "$(dirname "$0")"; UV=~/venv/bin/uv; OUT=results/twostage_entropy.jsonl; : > $OUT
for v in 1.17.3 1.18.5 1.19.0 1.21.0 2.5.5; do
 for py in 3.8 3.10 3.12; do env=data/envs/t$v-$py
  if $UV venv -q -p $py $env >/dev/null 2>&1 && $UV pip install -q -p $env/bin/python --only-binary :all: "numpy==$v" >/dev/null 2>&1; then
   $env/bin/python -I twostage_entropy.py >> $OUT; rm -rf $env; break; fi; rm -rf $env; done; done
echo DONE
