"""For each change pair, say what kind of change it is: how many elements differ, by how much."""
import numpy as np, os
pairs = [("1.17.3","1.17.4","G.integers_u8"),("1.18.2","1.18.3","G.mvnormal"),("1.18.5","1.19.0","G.dirichlet_small_alpha"),
 ("1.19.4","1.19.5","G.mvnormal"),("1.19.5","1.20.0","G.mvnormal"),("1.20.3","1.21.0","G.geometric"),("1.20.3","1.21.0","G.rayleigh"),
 ("1.20.3","1.21.0","L.rayleigh"),("1.21.6","1.22.0","G.pareto"),("1.21.6","1.22.0","G.power"),("1.21.6","1.22.0","G.random_f32"),("2.3.3","2.3.4","G.wald")]
for a, b, n in pairs:
    pa, pb = f"data/dumps/{a}/{n}.npy", f"data/dumps/{b}/{n}.npy"
    if not (os.path.exists(pa) and os.path.exists(pb)): print(n, a, b, 'missing'); continue
    x, y = np.load(pa), np.load(pb)
    if x.shape != y.shape or x.dtype != y.dtype:
        print(f"{n} {a}->{b}: shape/dtype {x.shape}{x.dtype} -> {y.shape}{y.dtype}")
    x = x.ravel().astype(np.float64); y = y.ravel().astype(np.float64)
    m = min(len(x), len(y)); x, y = x[:m], y[:m]
    ne = x != y
    rel = np.abs(x - y) / np.maximum(np.abs(x), 1e-300)
    first = int(np.argmax(ne)) if ne.any() else -1
    ulp = np.abs(x - y) / np.spacing(np.abs(x)) if ne.any() else np.zeros(1)
    print(f"{n} {a}->{b}: {ne.sum()}/{m} differ, first at {first}, max rel {rel.max():.2e}, median rel(differing) {np.median(rel[ne]) if ne.any() else 0:.2e}, max ulp {ulp[ne].max() if ne.any() else 0:.0f}, mean {x.mean():.4f} vs {y.mean():.4f}")
