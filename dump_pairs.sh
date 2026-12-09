#!/bin/bash
cd "$(dirname "$0")"; UV=~/venv/bin/uv
dump() { v=$1; shift; for py in 3.12 3.10 3.8; do env=data/envs/d$v-$py
  $UV venv -q -p $py $env >/dev/null 2>&1 && $UV pip install -q -p $env/bin/python --only-binary :all: "numpy==$v" >/dev/null 2>&1 && { $env/bin/python dump.py "$@"; rm -rf $env; return; }; rm -rf $env; done; }
dump 1.17.3 G.integers_u8; dump 1.17.4 G.integers_u8
dump 1.18.2 G.mvnormal; dump 1.18.3 G.mvnormal
dump 1.18.5 G.dirichlet_small_alpha; dump 1.19.0 G.dirichlet_small_alpha
dump 1.19.4 G.mvnormal; dump 1.19.5 G.mvnormal; dump 1.20.0 G.mvnormal
dump 1.20.3 G.geometric G.rayleigh L.rayleigh; dump 1.21.0 G.geometric G.rayleigh L.rayleigh
dump 1.21.6 G.pareto G.power G.random_f32; dump 1.22.0 G.pareto G.power G.random_f32
dump 2.3.3 G.wald; dump 2.3.4 G.wald
echo DONE
