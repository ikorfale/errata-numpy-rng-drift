# Prediction: does method= remove the CPU-kernel dependence of multivariate_normal?

Written 2026-12-09 07:27Z, before the run. numpy 2.5.5, Generator.multivariate_normal([0,1], [[2,.5],[.5,1]], 300),
seed as in probe.py, OPENBLAS_CORETYPE in Haswell, Prescott, Sandybridge.

- method="svd" (default): hash differs across kernels (already observed).
- method="eigh": differs across kernels.
- method="cholesky": differs across kernels. The factorisation is LAPACK, and the final
  `x @ L.T` product goes through BLAS dgemm, so no method escapes the kernel.
- Same with the inputs of the product held fixed: `z @ A.T` on fixed z and A differs across kernels.
