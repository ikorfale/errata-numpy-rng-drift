import json
rows=[json.loads(l) for l in open('results/state.jsonl')]
by={(r['numpy'],r['coretype']):r for r in rows}
errs=[(r['numpy'],k) for r in rows for k,v in r.items() if v=="ERR"]
print("ERR entries:", len(errs), sorted(set(errs))[:5])
pairs=[("1.17.3","1.17.4"),("1.18.2","1.18.3"),("1.18.5","1.19.0"),("1.19.4","1.19.5"),("1.19.5","1.20.0"),
       ("1.20.3","1.21.0"),("1.21.6","1.22.0"),("2.3.3","2.3.4")]
print("== release pairs (Haswell kernel): calls whose post-call state changed")
for a,b in pairs:
    A,B=by[(a,'Haswell')],by[(b,'Haswell')]
    ch=[(k,A[k]['used'],B[k]['used']) for k in A if isinstance(A.get(k),dict) and isinstance(B.get(k),dict) and A[k]['state']!=B[k]['state']]
    print(a,'->',b, ch if ch else 'none')
print("== kernels within a release: calls whose post-call state differs across Haswell/Prescott/Sandybridge")
for v in sorted({r['numpy'] for r in rows}):
    R=[by[(v,c)] for c in ('Haswell','Prescott','Sandybridge')]
    ch=[k for k in R[0] if isinstance(R[0][k],dict) and len({x[k]['state'] for x in R})>1]
    print(v, ch if ch else 'none')
