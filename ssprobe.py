import numpy as np, json
from numpy.random import SeedSequence
S=20261209
o={"numpy":np.__version__,
 "plain":SeedSequence(S).generate_state(2).tolist(),
 "spawn_key1":SeedSequence(S,spawn_key=(1,)).generate_state(2).tolist(),
 "spawn()[1]":SeedSequence(S).spawn(2)[1].generate_state(2).tolist(),
 "entropy_list":SeedSequence([S,1]).generate_state(2).tolist(),
 "big_entropy":SeedSequence(2**70+S).generate_state(2).tolist()}
print(json.dumps(o))
