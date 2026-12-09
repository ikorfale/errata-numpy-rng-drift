#!/usr/bin/env python3
"""rngdrift — find seeded numpy random calls whose output changed between two numpy releases.

    python3 rngdrift.py PATH... --from 1.18.5 --to 2.2.0

Reads Python files with `ast` (nothing is imported or run) and reports every call that matches a change
measured in https://github.com/ikorfale/errata-numpy-rng-drift (83 wheels, numpy 1.17.3-2.5.5, x86-64 Linux).
Exit code: 0 nothing in range, 1 at least one finding in range, 2 usage error.

Limits, said plainly: the receiver of a call is resolved only by simple, same-file assignment
(`rng = np.random.default_rng(...)`, `rs = np.random.RandomState(...)`, `np.random.<fn>` = legacy global).
Anything else is reported as `receiver unknown` and matched against both the Generator and RandomState rows.
Argument conditions (dtype=uint8, alpha < 0.1, float32) are checked only when written as literals; when they
cannot be read the finding says `condition unverified`. Only changes seen in the measurement are known:
a release outside 1.17.3-2.5.5 or a platform other than x86-64 Linux is not covered.
"""
import argparse, ast, os, re, sys

# (method, api, first release with new output, kind, shifts later draws, condition, note)
# api: G = Generator, R = RandomState / np.random.* legacy, S = SeedSequence
# kind: values = unrelated new draws; rounding = same draws, last bits; cpu = differs by OpenBLAS kernel
CHANGES = [
    ('integers', 'G', '1.17.4', 'values', True, 'uint8', 'bias fix gh-14781; 250 -> 321 raw words'),
    ('multivariate_normal', 'G', '1.18.3', 'rounding', False, None, 'svd product rewritten with gh-15916'),
    ('dirichlet', 'G', '1.19.0', 'values', True, 'alpha<0.1', 'gh-14924, all alpha < 0.1; 1845 -> 1200 raw words'),
    ('SeedSequence.spawn_key', 'S', '1.19.0', 'values', True, None, 'spawned children re-mixed, gh-16551; use SeedSequence([seed, stage])'),
    ('spawn', 'S', '1.19.0', 'values', True, None, 'spawned children re-mixed, gh-16551 (small integer seeds)'),
    ('geometric', 'G', '1.21.0', 'values', True, None, 'gh-18666; 2000 -> 2079 raw words'),
    ('rayleigh', 'G', '1.21.0', 'values', True, None, 'gh-18666'),
    ('rayleigh', 'R', '1.21.0', 'rounding', False, None, 'log(1-u) -> log1p(-u): 1 ulp in ~4% of draws, undocumented'),
    ('pareto', 'G', '1.22.0', 'rounding', False, None, 'exp(x)-1 -> expm1(x), <= 5.5e-12 relative'),
    ('power', 'G', '1.22.0', 'rounding', False, None, 'exp(x)-1 -> expm1(x)'),
    ('random', 'G', '1.22.0', 'rounding', False, 'float32', 'float32 draws moved up by 2^-24 in ~half'),
    ('wald', 'G', '2.3.4', 'rounding', False, None, 'gh-29609 negative-sample fix, <= 16 ulp'),
]
# Changes that came and went, or depend on the machine rather than the release
WINDOWS = [('multivariate_normal', 'G', '1.19.5', '1.20.0', 'rounding', 'OpenBLAS 0.3.13 Haswell kernel only')]
CPU_DEPENDENT = {('multivariate_normal', 'G'), ('multivariate_normal', 'R')}

LEGACY_FUNCS = {'rand', 'randn', 'randint', 'random_sample', 'random', 'seed', 'rayleigh', 'multivariate_normal',
                'normal', 'uniform', 'choice', 'shuffle', 'permutation', 'dirichlet', 'geometric', 'pareto', 'power', 'wald'}
WATCH = {c[0] for c in CHANGES} | {'multivariate_normal'}

def V(s):
    m = re.fullmatch(r'(\d+)\.(\d+)(?:\.(\d+))?', s.strip())
    if not m: raise argparse.ArgumentTypeError(f'not a numpy version: {s!r} (want e.g. 1.21.0)')
    return tuple(int(x or 0) for x in m.groups())

def crossed(first_new, lo, hi):
    """A change at release first_new is crossed going from lo to hi (either direction)."""
    a, b = sorted((lo, hi)); return a < V(first_new) <= b

def dotted(node):
    parts = []
    while isinstance(node, ast.Attribute): parts.append(node.attr); node = node.value
    if isinstance(node, ast.Name): parts.append(node.id); return '.'.join(reversed(parts))
    return None

def ctor_api(call):
    """API made by a constructor call, or None."""
    if not isinstance(call, ast.Call): return None
    name = dotted(call.func) or ''
    last = name.rsplit('.', 1)[-1]
    if last in ('default_rng', 'Generator'): return 'G'
    if last in ('RandomState', 'check_random_state'): return 'R'   # sklearn's check_random_state returns RandomState
    return None

# An unresolved receiver is matched only when its name looks like a random generator; otherwise `.power(...)`
# on statsmodels power classes, arrays or sympy objects floods the report (first run on 4 projects, 09.12:
# 260 of 398 findings were unresolved `.power` calls). --all-receivers turns this off.
RNG_NAME = re.compile(r'(^|_)(rng|rngs|random|rand|prng|gen|generator|rs|rstate|random_state|state|seed|bitgen)(_|$|\d)', re.I)

def literal(node):
    try: return ast.literal_eval(node)
    except Exception: return None

def condition_state(cond, call):
    """True = condition holds, False = it does not, None = cannot tell statically."""
    if cond is None: return True
    kw = {k.arg: k.value for k in call.keywords if k.arg}
    if cond in ('uint8', 'float32'):
        d = kw.get('dtype')
        if d is None: return False                     # default dtype is int64 / float64
        txt = dotted(d) or (literal(d) if isinstance(literal(d), str) else None) or ast.unparse(d)
        if cond in str(txt): return True
        if isinstance(d, (ast.Attribute, ast.Constant)): return False
        return None
    if cond == 'alpha<0.1':
        a = kw.get('alpha', call.args[0] if call.args else None)
        val = literal(a) if a is not None else None
        if isinstance(val, (list, tuple)) and val and all(isinstance(x, (int, float)) for x in val):
            return all(x < 0.1 for x in val)
        return None
    return None

class Scan(ast.NodeVisitor):
    def __init__(self, path, all_receivers=False):
        self.path, self.found, self.env, self.unresolved, self.all = path, [], {}, 0, all_receivers
    def visit_Assign(self, node):
        api = ctor_api(node.value)
        for t in node.targets:
            key = dotted(t)
            if key: self.env[key] = api       # None clears a stale binding
        self.generic_visit(node)
    def visit_Call(self, node):
        name = dotted(node.func) or ''
        if name.rsplit('.', 1)[-1] == 'SeedSequence' and any(k.arg == 'spawn_key' for k in node.keywords):
            self.found.append((node, 'SeedSequence.spawn_key', 'S', name))
        elif isinstance(node.func, ast.Attribute) and node.func.attr in WATCH | {'spawn'}:
            meth, recv = node.func.attr, node.func.value
            rname = dotted(recv)
            if meth == 'spawn': api = 'S'
            elif rname in ('np.random', 'numpy.random') and meth in LEGACY_FUNCS: api = 'R'
            elif ctor_api(recv): api = ctor_api(recv)
            elif rname in self.env and self.env[rname]: api = self.env[rname]
            else: api = '?'
            if api == '?' and not (self.all or RNG_NAME.search((rname or '').rsplit('.', 1)[-1])):
                self.unresolved += 1
            else:
                self.found.append((node, meth, api, name))
        self.generic_visit(node)

def check(paths, lo, hi, all_receivers=False):
    out = []
    files = []
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, fs in os.walk(p):
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('node_modules', '__pycache__', 'venv', '.venv')]
                files += [os.path.join(root, f) for f in fs if f.endswith('.py')]
        else: files.append(p)
    skipped = unresolved = 0
    for f in sorted(files):
        try: tree = ast.parse(open(f, encoding='utf-8', errors='replace').read(), f)
        except SyntaxError: skipped += 1; continue
        s = Scan(f, all_receivers); s.visit(tree); unresolved += s.unresolved
        for node, meth, api, name in s.found:
            for (m, a, first, kind, shifts, cond, note) in CHANGES:
                if m != meth or (api != '?' and a != api and not (a == 'S' and api == 'S')): continue
                if api == '?' and a == 'S': continue
                if not crossed(first, lo, hi): continue
                cs = condition_state(cond, node)
                if cs is False: continue
                out.append(dict(file=f, line=node.lineno, call=ast.unparse(node)[:90], api={'G': 'Generator', 'R': 'RandomState', 'S': 'SeedSequence'}[a],
                                receiver_known=api != '?', release=first, kind=kind, shifts_later=shifts,
                                condition=cond, condition_verified=cs is True or cond is None, note=note))
            for (m, a, start, end, kind, note) in WINDOWS:
                inside = lambda v: V(start) <= v < V(end)
                if m == meth and api in (a, '?') and inside(lo) != inside(hi):   # one side has the excursion, the other not
                    out.append(dict(file=f, line=node.lineno, call=ast.unparse(node)[:90], api='Generator', receiver_known=api != '?',
                                    release=f'{start} (until {end})', kind=kind, shifts_later=False, condition=None,
                                    condition_verified=True, note=note))
            if (meth, api) in CPU_DEPENDENT or (meth == 'multivariate_normal' and api == '?'):
                out.append(dict(file=f, line=node.lineno, call=ast.unparse(node)[:90], api='Generator/RandomState',
                                receiver_known=api != '?', release='any', kind='cpu', shifts_later=False, condition=None,
                                condition_verified=True, note='output depends on the OpenBLAS kernel picked at run time (CPU), in every release'))
    return out, len(files), skipped, unresolved

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--from', dest='lo', type=V, required=True, help='numpy version your seeded results came from')
    ap.add_argument('--to', dest='hi', type=V, required=True, help='numpy version you move to')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--all-receivers', action='store_true', help='also match calls whose receiver is unresolved and not named like an RNG')
    a = ap.parse_args(argv)
    found, n, skipped, unresolved = check(a.paths, a.lo, a.hi, a.all_receivers)
    if a.json:
        import json; print(json.dumps({'files': n, 'skipped_unparseable': skipped, 'unresolved_not_rng_named': unresolved, 'findings': found}, indent=1))
    else:
        for x in found:
            tags = [x['kind'], 'shifts every later draw' if x['shifts_later'] else 'stays inside the call']
            if not x['receiver_known']: tags.append('receiver unknown')
            if not x['condition_verified']: tags.append(f"condition unverified: {x['condition']}")
            print(f"{x['file']}:{x['line']}: {x['api']} changed in {x['release']} [{', '.join(tags)}] {x['call']}\n    {x['note']}")
        print(f"rngdrift: {len(found)} finding(s) in {n} file(s)" + (f", {skipped} unparseable" if skipped else '')
              + (f"; {unresolved} watched call(s) on receivers not named like an RNG skipped (--all-receivers shows them)" if unresolved else ''), file=sys.stderr)
    return 1 if any(x['release'] != 'any' for x in found) else 0

if __name__ == '__main__':
    sys.exit(main())
