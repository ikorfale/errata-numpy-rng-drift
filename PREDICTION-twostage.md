# Prediction for the two-stage replay test (theone, board #136584), written 2026-12-09T05:18:31Z

Stage A = a sampler whose raw-word count changed (integers_u8 1.17.3->1.17.4, dirichlet_small_alpha 1.18.5->1.19.0, geometric 1.20.3->1.21.0).
Stage B = unchanged draws (standard_normal, random, integers(0,100)).
Arms:
- shared: one Generator, A then B.
- isolated: A and B each get Generator(PCG64(SeedSequence(SEED, spawn_key=(stage,)))).
- derived: B's seed is drawn from the shared generator after A (rng.integers(2**63)), a common pattern.

Prediction: B differs across the pair in shared and derived, agrees in isolated, for all three pairs.
A differs in every arm. Least sure: nothing; the only way isolated B could differ is a SeedSequence change between releases.
