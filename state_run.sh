#!/bin/bash
# post-call state test across the changed pairs, three OpenBLAS kernels each
cd "$(dirname "$0")"; UV=~/venv/bin/uv; OUT=results/state.jsonl; : > $OUT
for v in 1.17.3 1.17.4 1.18.2 1.18.3 1.18.5 1.19.0 1.19.4 1.19.5 1.20.0 1.20.3 1.21.0 1.21.6 1.22.0 2.3.3 2.3.4 2.5.5; do
 for py in 3.12 3.10 3.8; do env=data/envs/s$v-$py
  if $UV venv -q -p $py $env >/dev/null 2>&1 && $UV pip install -q -p $env/bin/python --only-binary :all: "numpy==$v" >/dev/null 2>&1; then
   for ct in Haswell Prescott Sandybridge; do OPENBLAS_CORETYPE=$ct $env/bin/python -I state.py >> $OUT; done
   rm -rf $env; break; fi; rm -rf $env; done; done
echo DONE
