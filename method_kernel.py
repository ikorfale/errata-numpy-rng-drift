"""Does method= remove the OpenBLAS kernel dependence of Generator.multivariate_normal?
Run under different OPENBLAS_CORETYPE values; prints one hash per method."""
import hashlib, json, sys
import numpy as np
SEED = 20261209
mean, cov = [0, 1], [[2, .5], [.5, 1]]
out = {"numpy": np.__version__}
for m in ("svd", "eigh", "cholesky"):
    x = np.random.default_rng(SEED).multivariate_normal(mean, cov, 300, method=m)
    out[m] = hashlib.sha256(x.tobytes()).hexdigest()[:16]
z = np.random.default_rng(1).standard_normal((300, 2)); A = np.linalg.cholesky(np.array(cov))
out["matmul"] = hashlib.sha256((z @ A.T).tobytes()).hexdigest()[:16]
out["chol_factor"] = hashlib.sha256(A.tobytes()).hexdigest()[:16]
print(json.dumps(out))
