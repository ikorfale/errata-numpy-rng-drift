#!/usr/bin/env python3
"""Tests: each fixture line's expected findings for a given range; also checks that the checker CAN fail."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rngdrift import check, V, main
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fixtures', 'sample.py')
def lines(lo, hi, kind=None):
    out, _, _, _ = check([F], V(lo), V(hi))
    return sorted((x['line'], x['release']) for x in out if kind is None or x['kind'] == kind)
# whole measured range: every intended line, nothing on the "no finding" lines (6, 8, 11, 13, 15)
full = lines('1.17.3', '2.5.5')
got = {l for l, _ in full}
expected = {5, 7, 9, 10, 11, 12, 13, 14, 16, 20, 22}
assert got == expected | {13}, full    # 13 = mvnormal: rounding 1.18.3 + cpu row
for quiet in (6, 8, 15, 17, 19):
    assert quiet not in got, (quiet, full)
# the unknown-alpha dirichlet is reported, marked unverified
out, _, _, _ = check([F], V('1.18.5'), V('1.19.0'))
e = [x for x in out if x['line'] == 9]
assert e and not e[0]['condition_verified'], out
# narrow range 1.20.3 -> 1.21.0: only geometric (G), rayleigh legacy x2, plus cpu row
assert {l for l, r in lines('1.20.3', '1.21.0') if r != 'any'} == {10, 11, 12, 22}, lines('1.20.3', '1.21.0')
# direction does not matter
assert lines('1.21.0', '1.20.3') == lines('1.20.3', '1.21.0')
# OpenBLAS excursion: 1.19.4 -> 1.19.5 visible, 1.19.4 -> 1.20.0 not (it came back)
assert any(r.startswith('1.19.5') for _, r in lines('1.19.4', '1.19.5'))
assert not any(r.startswith('1.19.5') for _, r in lines('1.19.4', '1.20.0'))
# no change inside 1.22.0 -> 2.3.3: only the cpu note, exit 0
assert all(r == 'any' for _, r in lines('1.22.0', '2.3.3'))
assert main([F, '--from', '1.22.0', '--to', '2.3.3']) == 0
# unresolved receivers: `other.wald` is skipped by default (not RNG-named), `random_state.wald` is kept
assert main([F, '--from', '2.3.3', '--to', '2.3.4']) == 1          # via line 20 random_state.wald
assert 18 not in {l for l, _ in lines('1.17.3', '2.5.5')}
_, _, _, unres = check([F], V('2.3.3'), V('2.3.4')); assert unres >= 1
assert main([F, '--from', '2.3.3', '--to', '2.3.4', '--all-receivers']) == 1
# sklearn idiom resolves to RandomState: legacy rayleigh found on line 22
assert (22, '1.21.0') in lines('1.20.3', '1.21.0')
# a non-RNG .power() is not reported (line 23)
assert 23 not in {l for l, _ in lines('1.17.3', '2.5.5')}
print('test_rngdrift: OK')
