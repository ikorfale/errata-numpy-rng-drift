# Prediction for the post-call state test (theone, board #136579), written 2026-12-09 02:04Z (file mtime 02:04:25; first state.jsonl line 02:04:53)

Question: when a seeded draw changed between releases (or OpenBLAS kernels), did the generator state after the call change too?
(state differs => every later call in a replay is shifted, even unchanged ones)

Prediction:
- same state (rounding-only changes, same number of draws): mvnormal 1.18.3, mvnormal OpenBLAS kernels, pareto/power 1.22.0, wald 2.3.4, L.rayleigh 1.21.0, random_f32 1.22.0
- different state (algorithm change, different number of raw words): integers_u8 1.17.4, dirichlet_small_alpha 1.19.0, geometric 1.21.0, G.rayleigh 1.21.0
- wald 2.3.4 least sure (negative-sample fix might add a redraw).
