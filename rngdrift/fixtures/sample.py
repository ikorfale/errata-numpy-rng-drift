import numpy as np
from numpy.random import SeedSequence, default_rng
rng = np.random.default_rng(1)
rs = np.random.RandomState(2)
a = rng.integers(0, 200, 10, dtype=np.uint8)      # G integers uint8 -> 1.17.4
b = rng.integers(0, 200, 10)                      # default int64: no finding
c = rng.dirichlet([0.01, 0.02, 0.03], 5)          # alpha < 0.1 -> 1.19.0
d = rng.dirichlet([1.0, 2.0], 5)                  # alpha >= 0.1: no finding
e = rng.dirichlet(alphas, 5)                      # unknown alpha: condition unverified
f = rng.geometric(0.2, 10)                        # 1.21.0 values
g = rs.rayleigh(1.0, 10)                          # legacy 1.21.0 rounding
h = np.random.rayleigh(1.0, 10)                   # legacy global 1.21.0 rounding
i = rng.multivariate_normal([0, 0], [[1, 0], [0, 1]])   # 1.18.3 rounding + cpu
j = SeedSequence(7, spawn_key=(1,))               # 1.19.0
k = SeedSequence([7, 1])                          # stable: no finding
l = rng.random(10, dtype=np.float32)              # 1.22.0
m = rng.random(10)                                # float64: no finding
n = other.wald(1, 1, 10)                          # receiver unknown -> G wald 2.3.4
o = rs.wald(1, 1, 10)                             # legacy wald: never changed
p = random_state.wald(1, 1, 10)                   # unresolved but RNG-named -> G wald 2.3.4
rs2 = check_random_state(0)
q = rs2.rayleigh(1.0, 10)                         # sklearn idiom -> legacy 1.21.0
r = analysis.power(effect_size=0.5, nobs=20)      # statsmodels-like .power: not an RNG
