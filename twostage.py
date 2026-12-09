"""Two-stage replay (theone #136584): does a changed stage-A sampler move unchanged stage-B draws?
Arms: shared generator / isolated per-stage SeedSequence / B seeded from the shared generator after A."""
import hashlib, json, os, sys
import numpy as np
from numpy.random import Generator, PCG64, SeedSequence
SEED = 20261209; N = 2000
A = {"integers_u8": lambda r: r.integers(0, 200, N, dtype=np.uint8),
     "dirichlet_small_alpha": lambda r: r.dirichlet([0.01, 0.02, 0.03], 300),
     "geometric": lambda r: r.geometric(0.2, N)}
def B(r): return np.concatenate([r.standard_normal(500), r.random(500), r.integers(0, 100, 500).astype(float)])
h = lambda x: hashlib.sha256(np.ascontiguousarray(x).astype('<f8').tobytes()).hexdigest()[:12]
out = {"numpy": np.__version__}
for name, f in A.items():
    r = Generator(PCG64(SEED)); a = f(r); out[f"{name}|shared|A"] = h(a); out[f"{name}|shared|B"] = h(B(r))
    ra = Generator(PCG64(SeedSequence(SEED, spawn_key=(0,)))); rb = Generator(PCG64(SeedSequence(SEED, spawn_key=(1,))))
    out[f"{name}|isolated|A"] = h(f(ra)); out[f"{name}|isolated|B"] = h(B(rb))
    r = Generator(PCG64(SEED)); f(r); child = Generator(PCG64(int(r.integers(2**63))))
    out[f"{name}|derived|B"] = h(B(child))
print(json.dumps(out))
