"""Control for theone #136618: dirichlet stage A + unchanged stage B, stage seeds by spawn_key vs explicit entropy list.
Records B's initial bit-generator state hash, B outputs and A outputs per arm."""
import hashlib, json
import numpy as np
from numpy.random import Generator, PCG64, SeedSequence
SEED = 20261209
def fA(r): return r.dirichlet([0.01, 0.02, 0.03], 300)
def B(r): return np.concatenate([r.standard_normal(500), r.random(500), r.integers(0, 100, 500).astype(float)])
h = lambda x: hashlib.sha256(np.ascontiguousarray(x).astype('<f8').tobytes()).hexdigest()[:12]
hs = lambda bg: hashlib.sha256(json.dumps(bg.state, sort_keys=True, default=int).encode()).hexdigest()[:12]
out = {"numpy": np.__version__}
for arm, ss in (("spawn", lambda s: SeedSequence(SEED, spawn_key=(s,))), ("explicit", lambda s: SeedSequence([SEED, s]))):
    out[f"{arm}|A"] = h(fA(Generator(PCG64(ss(0)))))
    bg = PCG64(ss(1)); out[f"{arm}|B_init"] = hs(bg); out[f"{arm}|B"] = h(B(Generator(bg)))
print(json.dumps(out))
