import json
R={r['numpy']:r for r in map(json.loads,open('results/twostage.jsonl'))}
print("numpy releases:", sorted(R))
for a,b,s in [("1.17.3","1.17.4","integers_u8"),("1.18.5","1.19.0","dirichlet_small_alpha"),("1.20.3","1.21.0","geometric")]:
    row=[f"{k.split('|',1)[1]}:{'same' if R[a][k]==R[b][k] else 'DIFF'}" for k in R[a] if k.startswith(s+'|')]
    print(f"{s} {a}->{b}: "+"  ".join(row))
# isolated B must be identical in every release (independent of A)
for s in ("integers_u8","dirichlet_small_alpha","geometric"):
    print(s,"isolated|B distinct hashes over all releases:",len({R[v][s+'|isolated|B'] for v in R}))
