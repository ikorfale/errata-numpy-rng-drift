"""For each call: fresh seeded generator, make the call, then record the full post-call state hash and
how many raw 64/32-bit words were consumed (position of the next 4 raw outputs in the reference stream)."""
import hashlib, json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_calls as P   # the same 105 calls as probe.py
K = 400000
SEED = P.SEED

def hj(d):
    def conv(x):
        if isinstance(x, dict): return {k: conv(v) for k, v in sorted(x.items())}
        if isinstance(x, np.ndarray): return x.astype('<i8').tolist()
        if isinstance(x, (np.integer,)): return int(x)
        if isinstance(x, (np.floating, float)): return float(x).hex()
        return x
    return hashlib.sha256(json.dumps(conv(d), sort_keys=True).encode()).hexdigest()[:16]

def locate(ref, nxt):
    for i in np.flatnonzero(ref == nxt[0]):
        if i + 4 <= len(ref) and (ref[i:i+4] == nxt).all(): return int(i)
    return -1

out = {"numpy": np.__version__, "coretype": os.environ.get("OPENBLAS_CORETYPE", "")}
# Generator / PCG64
if hasattr(np.random, 'default_rng'):
    ref = np.random.PCG64(SEED).random_raw(K)
    for name, f in P.common + P.gen_only:
        r = np.random.default_rng(SEED)
        try: f(r)
        except Exception as e: out["G." + name] = "ERR"; continue
        st = r.bit_generator.state
        nxt = np.random.PCG64(); nxt.state = st
        out["G." + name] = {"state": hj(st), "used": locate(ref, nxt.random_raw(4)),
                            "buf": int(st.get("has_uint32", 0))}
# legacy RandomState / MT19937
r0 = np.random.RandomState(SEED).get_state(legacy=False)
m = np.random.MT19937(); m.state = {"bit_generator": "MT19937", "state": r0["state"]}
ref = m.random_raw(K)
for name, f in P.common + P.leg_only:
    r = np.random.RandomState(SEED)
    try: f(r)
    except Exception: out["L." + name] = "ERR"; continue
    st = r.get_state(legacy=False)
    m = np.random.MT19937(); m.state = {"bit_generator": "MT19937", "state": st["state"]}
    out["L." + name] = {"state": hj(st), "used": locate(ref, m.random_raw(4)),
                        "gauss": int(st.get("has_gauss", 0))}
json.dump(out, sys.stdout, sort_keys=True); print()
