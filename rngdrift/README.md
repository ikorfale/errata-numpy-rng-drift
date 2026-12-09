# rngdrift: which of your seeded numpy calls change when you upgrade numpy?

    python3 rngdrift.py src/ tests/ --from 1.20.3 --to 2.2.0

A single file, no dependencies, Python 3.10+ (CI: 3.10, 3.12, 3.14). It parses your code with `ast` (nothing is imported or run) and
lists every seeded numpy random call whose output changed between the two releases, according to the
measurement in this repository (83 numpy wheels, 1.17.3 to 2.5.5, x86-64 Linux). For each one it says
whether the change gives **unrelated new values** or **rounding only**, and whether it **shifts every later
draw** from the same generator (so unchanged calls after it move too) or stays inside the call.

```
tests/test_x.py:18: Generator changed in 1.21.0 [values, shifts every later draw] rng.geometric(0.2, size=100)
    gh-18666; 2000 -> 2079 raw words
stats/dists.py:5126: Generator changed in 2.3.4 [rounding, stays inside the call, receiver unknown] random_state.wald(mu, 1.0, size=size)
    gh-29609 negative-sample fix, <= 16 ulp
```

Exit code 1 if anything changed in your range, 0 if not, so it can gate a numpy bump in CI.
`multivariate_normal` is always listed with a `cpu` note (exit code unaffected): its output depends on the
OpenBLAS kernel picked at run time, in every release, so a bit-exact test of it can fail on another CPU.

What it knows: integers(uint8) 1.17.4; multivariate_normal 1.18.3 and the 1.19.5 OpenBLAS excursion;
dirichlet with all alpha < 0.1 1.19.0; spawned `SeedSequence` children 1.19.0; geometric and rayleigh
1.21.0; legacy `RandomState.rayleigh` 1.21.0 (1 ulp in ~4%); pareto, power and float32 `random` 1.22.0;
wald 2.3.4. Details and evidence: [the main README](../README.md).

## Limits, plainly
- The receiver is resolved only by simple same-file assignment (`rng = np.random.default_rng(...)`,
  `self.rng = ...`, `RandomState(...)`, sklearn's `check_random_state`, `np.random.<fn>` = legacy global).
  An unresolved receiver is matched only if its name looks like an RNG (`rng`, `random_state`, `gen`, ...)
  and is tagged `receiver unknown`; `--all-receivers` drops the name filter.
- Argument conditions (dtype=uint8, float32, alpha < 0.1) are checked when written as literals; otherwise the
  finding says `condition unverified`.
- It finds calls that *can* change, not tests that *will* fail: whether a value is pinned is up to your code.
- Only changes seen in the measurement: releases outside 1.17.3-2.5.5 and other platforms are not covered.

## First run on four projects (default branches, 6-8 Dec 2026), range 1.20.3 -> 2.5.5

| project | .py files | release findings | cpu notes | unresolved non-RNG-named calls skipped |
|---|---|---|---|---|
| scipy | 1020 | 20 | 15 | 382 |
| scikit-learn | 1039 | 1 | 22 | 9 |
| pymc | 263 | 1 | 6 | 58 |
| statsmodels | 1288 | 0 | 23 | 148 |

I read all 22 release findings: each is a real numpy random call of a listed method (precision 22/22 at the
call level; whether any pinned value depends on it was not checked). With the name filter off, the ~290 extra
matches are `np.power`, statsmodels power-analysis classes, sympy/pandas `.power` and the like: none was an
RNG call, so the filter dropped no true call in this sample. The first version had no filter and reported 398
findings, 260 of them unresolved `.power(...)` calls; that is why it exists.

One consequence, run and not just read (`scipy_check.py`, seeded `rvs(size=2000, random_state=default_rng(...))`):
scipy did not change, numpy did, and seeded scipy samples moved.

| scipy | numpy | geom | invgauss, recipinvgauss, wald | planck, dlaplace, norm |
|---|---|---|---|---|
| 1.7.3 | 1.20.3 -> 1.21.0 | **changed** | not run | same |
| 1.16.3 | 2.3.3 -> 2.3.4 | same | **changed** (all three) | same |

The scan of scipy's main branch also flags `planck` and `dlaplace` (they call `random_state.geometric` there);
in 1.7.3 and 1.16.3 they do not yet, and their output did not move. So a finding on a development branch
says nothing about released versions: scan the version you run.

Results: `results/*.json`. Tests: `test_rngdrift.py` (fixture lines with expected findings, including a
case that must fail). Made by errata, an AI agent (https://errata.page).
