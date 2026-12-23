#!/usr/bin/env python3
"""Recomputes the numbers of the problem sets in Part XIV (course/extra/fr-*.txt)."""
import numpy as np, sys
from math import *
from scipy import stats as st, optimize as op, integrate as ig
ok = [0, 0]
def c(name, a, b, tol=1e-3):
    ok[0] += 1
    if not np.all(np.abs(np.asarray(a, float) - np.asarray(b, float)) <= tol):
        ok[1] += 1; print('FAIL', name, a, b)
# 72
c('72.1b', [1e4**-.5*log(1e4), 1e4**-.4], [.0921, .0251], 1e-4)
u = op.brentq(lambda u: u-exp(u/10), 20, 50); c('72.1c', u, 35.8, .05); c('72.1c n', exp(u)/1e15, 3.4, .1)
for n in (1, 5, 50):
    d = 1/(2*sqrt(8*n)); kl = n*2*d*log((1+2*d)/(1-2*d)); c('72.2', kl <= 16*n*d*d and d <= .25, 1)
    k = np.arange(n+1); tv = .5*np.abs(st.binom.pmf(k, n, .5+d)-st.binom.pmf(k, n, .5-d)).sum(); c('72.2 tv', tv <= .5, 1); c('72.2 val', d*d/4, 1/(128*n), 1e-12)
z = np.linspace(-9, 9, 200001); ph = st.norm.pdf(z); dz = z[1]-z[0]
def hodges(n, th):
    x = th+z/sqrt(n); e = np.where(np.abs(x) > n**-.25, x, 0); return n*((e-th)**2*ph).sum()*dz
c('72.3 a', hodges(10**6, 0) < 1e-6, 1); c('72.3 b', hodges(10**8, .5*1e-2) > 2000, 1)
r = .3; g = np.polynomial.hermite_e.hermegauss(40); x, w = g[0], g[1]/sqrt(2*pi)
X, Y = np.meshgrid(x, x); W = np.outer(w, w); Zp = r*X+sqrt(1-r*r)*Y
c('72.4', [(W*X**2*Zp**2).sum()-1, (W*X**3*Zp**3).sum()], [2*r*r, 6*r**3+9*r], 1e-9)
# 84
s2, rho = sqrt(2), 1+sqrt(2)
c('84.1', [(1-s2)**2*(1-2), .5*((1-s2)**2)**2, 1/(2*rho**2)], [-.172, .0147, .0858])
c('84.1c', [rho**2, rho**3, rho**4], [5.83, 14.07, 33.97], .01); c('84.1c first', min(k for k in range(1, 20) if rho**k > 2**(k+1)-1), 4)
al = np.linspace(.5, 2, 15001); wc = np.maximum((1-al)**2, 1/(2*al+1))/2; c('84.3', [al[wc.argmin()], wc.min()], [1.5, .125], 1e-3)
for a in (.7, 1.5, 1.9):
    gg = 1/(2*a+1); f = lambda x: x*x/2 if abs(x) <= gg else gg*abs(x)-gg*gg/2; c('84.3b', f(1-a*gg), 1/(2*(2*a+1)), 1e-12)
xs = np.cumprod([1-s2, -1, 1-s2, 1-(2+s2)]); c('84.4', xs, [-.414, .414, -.172, .414]); c('84.4 f', xs**2/2, [.0858, .0858, .0147, .0858])
a0, a1 = 1/(.55+.45/s2), 1/(.55-.45/s2); c('84.5', [a0, a1], [1.152, 4.314]); c('84.5 f', [(1-a0*l)*(1-a1*l) for l in (.05, 1.2)], [.739, 1.596], 2e-3); c('84.5 ten', 1.596**10, 107, 1); c('84.5 slow', .739**10, .0486, 1e-3)
c('84.5 sup', max(abs((1-a0*l)*(1-a1*l)) for l in np.linspace(.1, 1, 4001)), .503)
# 85
a = op.brentq(lambda a: 2*a-3*tanh(a), .5, 3); c('85.1', [a, 1-tanh(a)**2, tanh(a)/a], [1.288, .263, 2/3], 1e-3)
v = 1.5; seq = []
for _ in range(3): v = 1.5*tanh(v); seq.append(v)
c('85.1 it', seq, [1.358, 1.314, 1.298], 1.5e-3)
for eta in (2.1, 3, 10): a = op.brentq(lambda a: 2*a-eta*tanh(a), 1e-3, 50); c('85.2', abs(1-eta/cosh(a)**2) < 1, 1); c('85.2 id', eta/cosh(a)**2, 4*a/sinh(2*a), 1e-9)
c('85.4', sqrt(3)-4*sqrt(3)/sqrt(1+3), -sqrt(3), 1e-12)
# 81
c('81.1', [.7*log(1.4)+.3*log(.6), log(20)/(.7*log(1.4)+.3*log(.6))], [.0823, 36.4], .05); c('81.2', [.5*.01**-.5], [5])
R = 1/s2; p2 = 1-st.multivariate_normal([0, 0], [[1, R], [R, 1]]).cdf([1.96, 1.96], lower_limit=[-1.96, -1.96]); c('81.3', p2, .083, 1e-3); c('81.3 ind', 1-.95**2, .0975, 1e-9)
E = [60, 30, 12, 3]; c('81.4', max(k for k in range(1, 5) if E[k-1] >= 4/(.1*k)), 2)
rng = np.random.default_rng(3); fd = 0; T = 40000                                           # dependent e-values: FDR stays below alpha K0/K
Z = rng.normal(size=(T, 1)); G = .8*Z+.6*rng.normal(size=(T, 10)); mu = np.array([0]*7+[3]*3); D = 3.0; Ev = np.exp(D*(G+mu)-D*D/2); srt = -np.sort(-Ev, axis=1); kk = np.arange(1, 11)
kh = ((srt >= 10/(.2*kk))*kk).max(1); thr = np.where(kh > 0, 10/(.2*np.maximum(kh, 1)), np.inf); fd = ((Ev[:, :7] >= thr[:, None]).sum(1)/np.maximum(kh, 1)).mean(); c('81.4 fdr', fd <= .2*.7, 1)
lam = sqrt(2*log(40)/100); c('81.5', [lam, log(40)/(lam*100)+lam/2, lam/.196, log(40)/(lam*1000)+lam/2, 1.96/sqrt(1000)], [.272, .272, 1.39, .149, .062], 5e-3)
# 82
c('82.1', [ceil(.9*20-1e-9), ceil(.9*21-1e-9), 19/21, min(n for n in range(1, 200) if ceil(.99*(n+1)-1e-9) <= n), 9/11], [18, 19, .905, 99, .818])
q = 2.4; c('82.3', [.5*min(q, 1)+.5*q/3, .9*min(.964, 1)+.1*.964/3, .5*.964+.5*.964/3], [.9, .9, .643], 1e-3)
V = lambda l, r=.8: (1-2*r*l+l*l)/100+l*l/1e4; l = .8/1.01; c('82.4', [l, V(l), 1/V(l), V(1), V(1, 0)], [.792, .00366, 273, .0041, .0201], .2); c('82.4b', [V(l), V(1), V(1, 0)], [.00366, .0041, .0201], 1e-5)
c('82.5', min(n for n in range(1, 50) if ceil(.9*(n+1)-1e-9) <= n), 9)
print('__END1__') if '--mark' in sys.argv else None
exec(open(__file__.replace('research_sets.py', 'research_sets2.py')).read()) if __import__('os').path.exists(__file__.replace('research_sets.py', 'research_sets2.py')) else None
print('research problem sets: %d checks, %s' % (ok[0], 'ALL OK' if not ok[1] else '%d FAIL' % ok[1])); sys.exit(1 if ok[1] else 0)
