#!/usr/bin/env python3
"""Numbers of the added problems M4.9 to M4.13 and S4.8 to S4.10."""
import itertools, sys
import numpy as np
from math import *
from scipy import integrate as ig
bad = 0
def c(n, a, b, t=1e-3):
    global bad
    if not np.all(np.abs(np.asarray(a, float)-np.asarray(b, float)) <= t): bad += 1; print('FAIL', n, a, b)
for n in (1, 5, 12): c('M4.10', (1-2.0**-n)*1+2.0**-n*(1-2.0**n), 0, 1e-12)
k = np.arange(1, 2000001); c('M4.11', (np.cos(k/1e4)/k**2).sum(), pi**2/6, 1e-3)
c('M4.12', ig.quad(lambda x: 500*sin(x/500)/(x*(1+x*x)), 1e-12, 400, limit=2000)[0], pi/2, 5e-3)
tot = zer = 0
for w in itertools.product((-1, 1), repeat=4):
    S = np.r_[0, np.cumsum(w)]; tot += abs(S[-1]); zer += (S[:-1] == 0).sum(); g = sum(np.sign(S[i])*w[i] for i in range(4)); c('S4.8 b', abs(S[-1]), g+(S[:-1] == 0).sum())
c('S4.8', [tot/16, zer/16], [1.5, 1.5])
rng = np.random.default_rng(2); N, M = 400, 20000; d = rng.normal(0, sqrt(2/N), (M, N)); W = np.cumsum(d, 1); c('S4.9', (W[:, N//2-1]*(W[:, -1]-W[:, N//4-1])).mean(), .5, .04)
d = rng.normal(0, sqrt(1/N), (M, N)); W = np.c_[np.zeros(M), np.cumsum(d, 1)]; al = .3; A = (((1-al)*W[:, :-1]+al*W[:, 1:])*d).sum(1); c('S4.10', [A.mean(), ((A-(W[:, -1]**2-1)/2-al)**2).mean()], [.3, 0], .02)
print('M4 and S4 additions:', 'ALL OK' if not bad else '%d FAIL' % bad); sys.exit(1 if bad else 0)
