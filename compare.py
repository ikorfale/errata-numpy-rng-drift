"""Read results JSONL; for each function, list the releases where its hash changes vs the previous release."""
import json, sys
from packaging.version import Version as V
rows = {}
overlap = {}
for line in open(sys.argv[1]):
    line = line.strip()
    if not line: continue
    r = json.loads(line)
    if 'skip' in r: print('skip', r['numpy'], r['skip']); continue
    k = r['numpy']
    if k in rows and rows[k]['python'] != r['python']:
        overlap.setdefault(k, []).append(r)
    else:
        rows[k] = r
vs = sorted(rows, key=V)
print(f"{len(vs)} releases probed: {vs[0]} .. {vs[-1]}")
for k, rs in overlap.items():
    for r in rs:
        diff = [f for f in rows[k] if f not in ('python',) and rows[k][f] != r.get(f)]
        print(f"overlap {k}: py{rows[k]['python']} vs py{r['python']}: {len(diff)} differ {diff[:8]}")
funcs = sorted({f for r in rows.values() for f in r if f not in ('numpy', 'python')})
changes = {}
for f in funcs:
    prev = None
    for v in vs:
        x = rows[v].get(f)
        if x is None: continue
        if prev is not None and x != prev[1]:
            changes.setdefault(f, []).append((prev[0], v, x.startswith('ERR') or prev[1].startswith('ERR')))
        prev = (v, x)
fam = {'G.': 0, 'L.': 0, 'BG': 0, 'Se': 0}
print(f"\n{len(funcs)} functions; changed at least once: {len(changes)}")
for f in funcs:
    if f in changes:
        print(f"  {f}: " + ", ".join(f"{a}->{b}{' (ERR)' if e else ''}" for a, b, e in changes[f]))
by_rel = {}
for f, cs in changes.items():
    for a, b, e in cs:
        by_rel.setdefault(b, []).append(f)
print("\nby release:")
for v in sorted(by_rel, key=V):
    print(f"  {v} ({'patch' if V(v).micro else 'minor'}): {len(by_rel[v])}: {' '.join(sorted(by_rel[v]))}")
