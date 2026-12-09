"""Dump raw output of named probe functions to data/dumps/<numpy>/<name>.npy"""
import sys, os, numpy as np
sys.argv, names = sys.argv[:1], sys.argv[1:]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probe.py')).read()
src = src.split('SEED = 20261209')[0]  # defs only
g = {'__name__': 'probe_defs'}
exec(src.replace('out = {"numpy"', 'out = {}; _x = {"numpy"'), g)
SEED = 20261209
table = {}
for p, lst in [('G.', g['common'] + g['gen_only']), ('L.', g['common'] + g['leg_only'])]:
    for n, f in lst: table[p + n] = f
d = f"data/dumps/{np.__version__}"; os.makedirs(d, exist_ok=True)
for n in names:
    r = np.random.default_rng(SEED) if n.startswith('G.') else np.random.RandomState(SEED)
    try: np.save(f"{d}/{n}.npy", np.asarray(table[n](r)))
    except Exception as e: print(n, 'ERR', e)
