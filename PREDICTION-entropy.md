# Prediction: explicit entropy-list control (theone #136618)
Written 2026-12-09T07:10Z, before running twostage_entropy.py.

Pair dirichlet(small alpha) -> unchanged B, releases 1.17.3, 1.18.5, 1.19.0, 1.21.0, 2.5.5.
- spawn arm (SeedSequence(seed, spawn_key=(stage,))): B initial state and B outputs differ 1.18.5 vs 1.19.0, equal within 1.17.3=1.18.5 and 1.19.0=1.21.0=2.5.5.
- explicit arm (SeedSequence([seed, stage])): B initial state and B outputs identical in all 5 releases.
- A (dirichlet) outputs differ 1.18.5 vs 1.19.0 in both arms (the sampler changed); so the explicit arm does not hide the changed A.
