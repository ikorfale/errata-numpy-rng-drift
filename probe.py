"""Hash seeded numpy random output, function by function. Prints JSON {name: sha256-prefix}."""
import hashlib, json, sys
import numpy as np

def h(a):
    a = np.asarray(a)
    if a.dtype.kind == 'f':
        a = a.astype('<f8')
    elif a.dtype.kind in 'iub':
        a = a.astype('<i8')
    return hashlib.sha256(a.tobytes()).hexdigest()[:16]

N = 2000
out = {"numpy": np.__version__, "python": sys.version.split()[0]}

def run(prefix, mk, calls):
    for name, f in calls:
        try:
            out[prefix + name] = h(f(mk()))
        except Exception as e:
            out[prefix + name] = "ERR:" + type(e).__name__

common = [
    ("random", lambda r: r.random(N) if hasattr(r, 'integers') else r.random_sample(N)),
    ("standard_normal", lambda r: r.standard_normal(N)),
    ("normal", lambda r: r.normal(3, 2, N)),
    ("standard_exponential", lambda r: r.standard_exponential(N)),
    ("exponential", lambda r: r.exponential(2.5, N)),
    ("gamma_small", lambda r: r.standard_gamma(0.3, N)),
    ("gamma_large", lambda r: r.standard_gamma(7.5, N)),
    ("beta", lambda r: r.beta(0.5, 0.7, N)),
    ("beta_big", lambda r: r.beta(3, 4, N)),
    ("chisquare", lambda r: r.chisquare(3, N)),
    ("noncentral_chisquare", lambda r: r.noncentral_chisquare(3, 2, N)),
    ("f", lambda r: r.f(3, 5, N)),
    ("standard_t", lambda r: r.standard_t(4, N)),
    ("standard_cauchy", lambda r: r.standard_cauchy(N)),
    ("lognormal", lambda r: r.lognormal(0, 1, N)),
    ("laplace", lambda r: r.laplace(0, 1, N)),
    ("logistic", lambda r: r.logistic(0, 1, N)),
    ("gumbel", lambda r: r.gumbel(0, 1, N)),
    ("weibull", lambda r: r.weibull(1.5, N)),
    ("pareto", lambda r: r.pareto(3, N)),
    ("power", lambda r: r.power(3, N)),
    ("rayleigh", lambda r: r.rayleigh(1, N)),
    ("wald", lambda r: r.wald(1, 2, N)),
    ("triangular", lambda r: r.triangular(0, 1, 3, N)),
    ("vonmises", lambda r: r.vonmises(0.5, 4, N)),
    ("vonmises_tiny_kappa", lambda r: r.vonmises(0.5, 1e-7, N)),
    ("uniform", lambda r: r.uniform(-2, 5, N)),
    ("binomial_small", lambda r: r.binomial(10, 0.3, N)),
    ("binomial_large", lambda r: r.binomial(1000, 0.4, N)),
    ("negative_binomial", lambda r: r.negative_binomial(5, 0.3, N)),
    ("poisson_small", lambda r: r.poisson(3, N)),
    ("poisson_large", lambda r: r.poisson(50, N)),
    ("geometric", lambda r: r.geometric(0.2, N)),
    ("hypergeometric", lambda r: r.hypergeometric(20, 30, 15, N)),
    ("hypergeometric_large", lambda r: r.hypergeometric(2000, 3000, 1500, N)),
    ("logseries", lambda r: r.logseries(0.9, N)),
    ("zipf", lambda r: r.zipf(2.5, N)),
    ("multinomial", lambda r: r.multinomial(20, [0.2, 0.3, 0.5], 200)),
    ("dirichlet", lambda r: r.dirichlet([0.5, 1, 2], 300)),
    ("dirichlet_small_alpha", lambda r: r.dirichlet([0.01, 0.02, 0.03], 300)),
    ("mvnormal", lambda r: r.multivariate_normal([0, 1], [[2, .5], [.5, 1]], 300)),
    ("permutation", lambda r: r.permutation(1000)),
    ("choice_noreplace", lambda r: r.choice(1000, 50, replace=False)),
    ("choice_p", lambda r: r.choice(10, 500, p=np.arange(1, 11) / 55)),
]

def shuffle_list(r):
    x = list(range(500)); r.shuffle(x); return x

gen_only = [
    ("integers_small", lambda r: r.integers(0, 10, N)),
    ("integers_big", lambda r: r.integers(0, 2**40, N)),
    ("integers_u8", lambda r: r.integers(0, 200, N, dtype=np.uint8)),
    ("random_f32", lambda r: r.random(N, dtype=np.float32)),
    ("normal_f32", lambda r: r.standard_normal(N, dtype=np.float32)),
    ("shuffle_list", shuffle_list),
    ("mvhypergeometric", lambda r: r.multivariate_hypergeometric([10, 20, 30], 15, 200)),
]
leg_only = [
    ("randint_small", lambda r: r.randint(0, 10, N)),
    ("randint_big", lambda r: r.randint(0, 2**40, N, dtype=np.int64)),
    ("shuffle_list", shuffle_list),
    ("tomaxint", lambda r: r.tomaxint(N) if hasattr(r, "tomaxint") else 0),  # 0 if absent: never fired in 1.17.3-2.5.5 (no hash change)
]

SEED = 20261209
if hasattr(np.random, 'default_rng'):
    run("G.", lambda: np.random.default_rng(SEED), common + gen_only)
    for bg in ["PCG64", "MT19937", "Philox", "SFC64", "PCG64DXSM"]:
        if hasattr(np.random, bg):
            run("BG." + bg + ".", lambda bg=bg: getattr(np.random, bg)(SEED),
                [("raw", lambda b: b.random_raw(N))])
    out["SeedSequence"] = h(np.random.SeedSequence(SEED).generate_state(16, np.uint64).view(np.int64))
run("L.", lambda: np.random.RandomState(SEED), common + leg_only)
json.dump(out, sys.stdout, sort_keys=True)
