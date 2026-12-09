#!/bin/bash
cd "$(dirname "$0")"; UV=~/venv/bin/uv
for v in 1.19.4 1.19.5 2.5.5; do for py in 3.12 3.10 3.8; do env=data/envs/b$v-$py
 if $UV venv -q -p $py $env >/dev/null 2>&1 && $UV pip install -q -p $env/bin/python --only-binary :all: "numpy==$v" >/dev/null 2>&1; then
  for ct in Haswell Prescott Sandybridge; do
   h=$(OPENBLAS_CORETYPE=$ct $env/bin/python -I probe.py | python3 -c "import json,sys;d=json.load(sys.stdin);print(\"G\",d[\"G.mvnormal\"],\"L\",d[\"L.mvnormal\"])")
   echo "$v $ct $h"; done; rm -rf $env; break; fi; rm -rf $env; done; done
