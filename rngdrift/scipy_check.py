import hashlib, numpy as np, scipy, scipy.stats as st
from numpy.random import default_rng
h = lambda x: hashlib.sha256(np.asarray(x, dtype='<f8').tobytes()).hexdigest()[:10]
r = {'np': np.__version__, 'scipy': scipy.__version__}
for name, d in [('geom', st.geom(0.2)), ('planck', st.planck(0.5)), ('dlaplace', st.dlaplace(0.8)), ('invgauss', st.invgauss(0.5)), ('recipinvgauss', st.recipinvgauss(0.5)), ('wald', st.wald()), ('norm', st.norm())]:
    r[name] = h(d.rvs(size=2000, random_state=default_rng(20261209)))
print(r)
