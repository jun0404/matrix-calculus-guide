#!/usr/bin/env python3
"""Independent checks of the numbers and formulas in Modules S1, S2, S7, S8 and in the new sections of Modules 65, 67
and 70. Run: python3 tools/numcheck/stoch.py. Simulations use fixed seeds, their tolerance is about four standard errors."""
import itertools
from math import *
import numpy as np
from fractions import Fraction as Fr
from scipy import stats as st, integrate, linalg as sl
n = bad = 0
def ok(name, a, b, tol=1e-9):
    global n, bad
    n += 1; e = float(np.max(np.abs(np.asarray(a, float) - np.asarray(b, float))))
    if not e <= tol:
        bad += 1; print('FAIL %s: %s against %s' % (name, a, b))
rng = np.random.default_rng(12)

# ---- S1
paths = list(itertools.product((1, -1), repeat=4)); win = lose = 0; L = []
for p in paths:
    s = np.cumsum(p)
    if 1 in s: win += 1
    else: L.append(s[-1])
ok('S1 deadline', [win / 16, np.mean(L)], [5 / 8, -5 / 3])
def ruin(p, a, b):            # exact linear equations on the states -a..b
    m = a + b + 1; A = np.eye(m); h = np.zeros(m); k = np.zeros(m); h[-1] = 1
    for i in range(1, m - 1): A[i, i + 1] -= p; A[i, i - 1] -= 1 - p; k[i] = 1
    return np.linalg.solve(A, h)[a], np.linalg.solve(A, k)[a]
u, t = ruin(.5, 3, 7); ok('fair', [u, t], [.3, 21])
u, t = ruin(18 / 37, 50, 50); ok('casino', u, .063, 5e-4); ok('casino time', t, 1620, 5)
u, t = ruin(.6, 5, 5); ok('sequential test', [1 - u, t], [.116, 19.2], 5e-2); ok('majority', st.binom.cdf(12, 25, .6), .154, 5e-4)
u, t = ruin(1 / 3, 1, 2); ok('unfair', [u, t], [1 / 7, 12 / 7])
u, t = ruin(.5, 999, 1); ok('one before -999', [u, t], [.999, 999], 1e-6)
def pattern(w):               # expected waiting time by first-step equations on prefixes
    k = len(w); A = np.eye(k); b = np.ones(k)
    for i in range(k):
        for c in 'HT':
            s = w[:i] + c; j = next(j for j in range(min(len(s), k), -1, -1) if s.endswith(w[:j]))
            if j < k: A[i, j] -= .5
    return np.linalg.solve(A, b)[0]
ok('patterns', [pattern('HH'), pattern('HT')], [6, 4])
ok('product', [.5 * log(.75), exp(100 * .5 * log(.75)) * 1e7], [-.144, 5.7], 5e-2)
g, s2 = .3, 2.; a = 5.
for _ in range(500): a = (1 - g) ** 2 * a + g * g * s2
ok('constant step', a, g * s2 / (2 - g))
v = [.5]; [v.append(.5 * (1 + v[-1] ** 2)) for _ in range(2)]; ok('three offers', v[1:], [.625, .6953], 1e-4)
U = rng.random((400000, 3)); r = np.where(U[:, 0] >= .625, U[:, 0], np.where(U[:, 1] >= .5, U[:, 1], U[:, 2])); ok('three offers simulated', r.mean(), .6953, 2e-3)
def up(x, a, b):
    c = 0; low = False
    for y in x:
        if y <= a: low = True
        elif y >= b and low: c += 1; low = False
    return c
ok('upcrossings', up([0, 3, 1, 4, 0, 5], 1, 3), 3)
for _ in range(20):           # the upcrossing inequality on the fair walk
    pass
S = np.cumsum(rng.choice((-1, 1), (20000, 40)), 1); ok('upcrossing inequality', 0, max(0, 2 * np.mean([up(x, -1, 1) for x in S[:4000]]) - np.maximum(-1 - S[:, -1], 0).mean() - .1), 0)
ok('Azuma', 0, max(0, st.binom.sf(64, 100, .5) - exp(-4.5)), 0)
x = np.zeros(20000); th = 1.5
for k in range(400): x -= (x - th + rng.standard_normal(20000)) / (k + 1)
ok('running average', [x.mean(), x.var() * 400], [1.5, 1], 5e-2)

# ---- S2
Q = np.array([[.5, .5], [.2, .3]]); N = np.linalg.inv(np.eye(2) - Q); ok('learning', N, [[2.8, 2], [.8, 2]]); ok('times', N.sum(1), [4.8, 2.8])
ok('without relapse', np.linalg.inv(np.eye(2) - np.array([[.5, .5], [0, .5]])).sum(1), [4, 2])
A = np.array([[1, -2 / 3, 0], [-2 / 3, 1, -1 / 3], [0, -1, 1]]); ok('cube', np.linalg.solve(A, np.ones(3)), [7, 9, 10])
def chain(p, m):
    A = np.eye(m); 
    for i in range(m):
        if i + 1 < m: A[i, i + 1] -= p
        A[i, 0] -= 1 - p
    return np.linalg.solve(A, np.ones(m))[0]
ok('restarts', [chain(.9, 10), chain(.9, 50) / 1930, 5 * chain(.9, 10)], [18.68, 1, 93.4], 2e-2)
mv = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
P = np.zeros((64, 64))
for x_ in range(8):
    for y_ in range(8):
        t_ = [(x_ + a, y_ + b) for a, b in mv if 0 <= x_ + a < 8 and 0 <= y_ + b < 8]
        for c, d in t_: P[8 * x_ + y_, 8 * c + d] = 1 / len(t_)
ok('knight', 1 + (P[0] @ np.append(0, np.linalg.solve(np.eye(63) - P[1:, 1:], np.ones(63)))), 168, 1e-8)
C = np.zeros((7, 7)); 
for i in range(7): C[i, (i + 1) % 7] = C[i, (i - 1) % 7] = .5
ok('cycle of 7', np.linalg.matrix_power(C, 200), np.full((7, 7), 1 / 7), 1e-6)
R = np.array([[.2, .8, 0], [.3, .3, .4], [.5, 0, .5]]); v = np.array([.2, .3, .5]); a = .15
G = (1 - a) * R + a * np.ones((3, 1)) * v; ok('random jumps', np.linalg.matrix_power(G, 300)[0], a * v @ np.linalg.inv(np.eye(3) - (1 - a) * R))
f = lambda s, p: 1 - p + p * s * s
q = 0.
for _ in range(2000): q = f(q, .6)
ok('extinction', q, 2 / 3); ok('mean after 20', 1.2 ** 20, 38, .5)
s_ = [1.]; [s_.append(s_[-1] - .5 * s_[-1] ** 2) for _ in range(20000)]; ok('critical', s_[1:4], [.5, .375, .3047], 1e-4); ok('critical rate', 20000 * s_[20000], 2, 5e-3)
z = np.ones(200000, int)
for _ in range(3): z = 2 * rng.binomial(z, .6)
s2 = .6 * 4 - 1.44; ok('variance of generation 3', z.var(), s2 * 1.44 * (1 + 1.2 + 1.44), .12); ok('mean of generation 3', z.mean(), 1.728, .02)
lam = 1.3; T_ = 2.; gaps = rng.exponential(1 / lam, (200000, 30)); S_ = np.cumsum(gaps, 1); Nn = (S_ <= T_).sum(1)
ok('counts', [np.mean(Nn == j) for j in range(4)], st.poisson.pmf(range(4), lam * T_), 6e-3)
ok('left sum', (Nn * (Nn - 1) / 2).mean(), lam ** 2 * T_ ** 2 / 2, .06); ok('right sum', (Nn * (Nn + 1) / 2).mean(), lam ** 2 * T_ ** 2 / 2 + lam * T_, .07)
idx = Nn; pad = np.concatenate([np.zeros((len(S_), 1)), S_], 1); gap = pad[np.arange(len(S_)), idx + 1] - pad[np.arange(len(S_)), idx]; ok('gap at a fixed time', gap.mean(), (2 - exp(-lam * T_)) / lam, 1e-2)
ok('three clocks', 1 / 3 + 1 / 2 + 1, 11 / 6)

# ---- S7
x_ = 1.; o = []
for d in (.3, -.5, .2, .4): x_ = .5 * x_ + d; o.append(x_)
ok('by hand', o, [.8, -.1, .15, .475])
mu, sg, T = .05, .5, 1.; be = 2 * mu + sg * sg
def rms(h, mil=0):
    M = round(T / h); e = mil * .5 * sg ** 4 * h * h
    return sqrt(((1 + mu * h) ** 2 + sg * sg * h + e) ** M - 2 * exp(mu * T) * (1 + mu * h + sg * sg * h + e) ** M + exp(be * T))
ok('Euler', [rms(1 / 4), rms(1 / 16), rms(1 / 64)], [.1033, .0524, .0263], 5e-5); ok('Milstein', [rms(1 / 4, 1), rms(1 / 16, 1)], [.0169, .0043], 5e-5)
ok('leading term', rms(1e-4) ** 2 / 1e-4, .5 * sg ** 4 * exp(be), 1e-4)
# one step of each scheme against quadrature
h = .25; zz, ww = np.polynomial.hermite_e.hermegauss(60); ww = ww / ww.sum(); dd = zz * sqrt(h)
ex = np.exp((mu - sg * sg / 2) * h + sg * dd); eu = 1 + mu * h + sg * dd; mi = eu + .5 * sg * sg * (dd * dd - h)
ok('mixed term', ww @ (eu * ex), exp(mu * h) * (1 + mu * h + sg * sg * h)); ok('Milstein mixed', ww @ (mi * ex), exp(mu * h) * (1 + mu * h + sg * sg * h + .5 * sg ** 4 * h * h)); ok('Milstein square', ww @ (mi * mi), (1 + mu * h) ** 2 + sg * sg * h + .5 * sg ** 4 * h * h)
ok('independent paths', sqrt(2 * exp(2 * mu) * (exp(sg * sg) - 1)), .79, 5e-3)
g_ = np.random.default_rng(1); d = g_.standard_normal((20000, 64)) / 8; S = np.exp(-.075 + .5 * d.sum(1)); r = []
for m in (4, 16, 64):
    dw = d.reshape(20000, m, 64 // m).sum(2); r.append(sqrt(((np.prod(1 + .05 / m + .5 * dw, axis=1) - S) ** 2).mean()))
ok('program of P7', r, [.1024, .0524, .0263], 6e-5)
ok('two schemes', [122.5 * .905, 122.5 * .8922, 100 * exp(.09)], [110.86, 109.29, 109.42], 6e-3)
ok('weak', [e - 1.1 ** 10, e - 1.05 ** 20, e - (2 * 1.05 ** 20 - 1.1 ** 10)], [.1245, .0650, .0054], 6e-5)
eps, c, vv = .01, .5, .3; best = min((vv / (eps ** 2 - u * u) * c / u, u) for u in np.linspace(1e-4, .00999, 20001)); ok('budget', [best[1], best[0] / (1.5 * sqrt(3) * vv * c / eps ** 3)], [eps / sqrt(3), 1], 1e-4)
ok('fine grid', sqrt(.0005 ** 2 + .3 / 392), .0277, 1e-4)
for th in (0, .5, 1):
    lm, s_1, h = .7, 1.1, .9; aa = lm * h; rr = (1 - (1 - th) * aa) / (1 + th * aa); ok('theta %s' % th, s_1 ** 2 * h / (1 + th * aa) ** 2 / (1 - rr * rr), s_1 ** 2 / (2 * lm + (2 * th - 1) * lm ** 2 * h))
ok('80/19', .8 / .19, 80 / 19); ok('bias of 4', 4 / (1 - .4 / 8), 80 / 19)
lm = 1.; h = .1; xx, NN = 1., 10          # path error of the linear equation, exact by covariance of (increment, integral)
V = np.array([[h, (1 - exp(-lm * h)) / lm], [(1 - exp(-lm * h)) / lm, (1 - exp(-2 * lm * h)) / (2 * lm)]]); K_ = np.linalg.cholesky(V); w = rng.standard_normal((200000, NN, 2)) @ K_.T
X = np.ones(200000); Y = np.ones(200000); mx = 1.
for k in range(NN): X = exp(-lm * h) * X + w[:, k, 1]; Y = (1 - lm * h) * Y + w[:, k, 0]; mx = max(mx, sqrt((X ** 2).mean()))
ok('path bound', 0, max(0, sqrt(((X - Y) ** 2).mean()) - h * (.5 * lm ** 2 * mx + lm * sqrt(1 / 3))), 0)

# ---- S8
x0 = .3; m_ = 4000; W = np.full(20000, x0); tau = np.zeros(20000); alive = np.ones(20000, bool); dt = 1e-3   # with the crossing correction of P5
for k in range(6000):
    j = np.where(alive)[0]
    if len(j) == 0: break
    o_ = W[j]; w_ = o_ + sqrt(dt) * rng.standard_normal(len(j)); hit = (w_ <= 0) | (w_ >= 1)
    pr = np.exp(-2 * np.clip(o_, 0, 1) * np.clip(w_, 0, 1) / dt) + np.exp(-2 * np.clip(1 - o_, 0, 1) * np.clip(1 - w_, 0, 1) / dt); hit |= rng.random(len(j)) < pr
    tau[j] += dt; W[j] = w_; alive[j[hit]] = False
ok('exit time', tau.mean(), .21, 7e-3)
ok('drift side', [(1 - exp(-2)) / (1 - exp(-4)), (1 - exp(-4)) / (1 - exp(-8)), (1 - exp(-2)) / (exp(4) - exp(-2))], [.881, .982, .0159], 5e-4)
Up = lambda x: (x * x - 1) ** 2 / 4
for e_, v1, v2, tol in ((.1, 66.3, 54.1, .1), (.05, 730, 659, 1), (.025, 102000, 97900, 200)):
    z_ = np.linspace(-2.6, 1, 720001); w_ = np.exp(-Up(z_) / e_); m1 = np.concatenate([[0], np.cumsum((w_[1:] + w_[:-1]) / 2) * (z_[1] - z_[0])]); k_ = z_ >= -1
    ok('double well %s' % e_, [np.trapezoid((np.exp(Up(z_[k_]) / e_) * m1[k_]), z_[k_]) / e_, 2 * pi / sqrt(2) * exp(.25 / e_)], [v1, v2], tol)
sv = lambda t: sum(4 / (pi * k) * sin(k * pi / 2) * exp(-k * k * pi * pi * t / 2) for k in range(1, 200, 2))
ok('survival', [sv(.1), 4 / pi * exp(-pi ** 2 / 20), sv(.5)], [.772, .777, .108], 5e-4)
ok('images against modes', sum(2 * integrate.quad(lambda y: 0, 0, 1)[0] for _ in [0]) + integrate.quad(lambda y: sum(st.norm.pdf(y - .5 + 2 * j, 0, sqrt(.1)) - st.norm.pdf(y + .5 + 2 * j, 0, sqrt(.1)) for j in range(-5, 6)), 0, 1)[0], sv(.1), 1e-8)
ok('half-line', 2 * st.norm.cdf(.1) - 1, .080, 5e-4); ok('search', [2. ** -8, 2. ** -98 * 1e30], [.0039, 3.2], 5e-2)
ok('negative Euler', st.norm.cdf(-.0103 / .005), .02, 5e-4)
ka, th_, si = 1.2, .5, .7; nu = 2 * ka * th_ / si ** 2; p_ = st.gamma(nu, scale=si ** 2 / (2 * ka)); ok('Gamma', [p_.mean(), p_.var()], [th_, si ** 2 * th_ / (2 * ka)])
y_, dl = .4, 1e-5; ok('flux', ka * (th_ - y_) * p_.pdf(y_) - .5 * si ** 2 * ((y_ + dl) * p_.pdf(y_ + dl) - (y_ - dl) * p_.pdf(y_ - dl)) / (2 * dl), 0, 1e-8)
Y_ = rng.standard_normal((200000, 3)) * .5; ok('squares', (Y_ ** 2).sum(1).mean(), .75, 1e-2)
ok('bridge', exp(-2 * .0025 / .01), .607, 5e-4)

# ---- new sections of 65, 67, 70
ok('area', sum((201 - i) ** 2 for i in range(1, 201)) / 200 ** 3, 1 / 3, 5e-3)
l4 = [sum(comb(l, k) * (2 * k - l) ** 4 for k in range(l + 1)) / 2 ** l for l in (1, 5, 9)]; ok('fourth moment', l4, [3 * l * l - 2 * l for l in (1, 5, 9)])
s_, r_ = .6, .7; lp = lambda x: -log(x) - (log(x) + s_ ** 2 * r_ / 2) ** 2 / (2 * s_ ** 2 * r_); x1 = 1.3; dlp = (lp(x1 + 1e-6) - lp(x1 - 1e-6)) / 2e-6
ok('reversed geometric', 2 * s_ ** 2 * x1 + s_ ** 2 * x1 ** 2 * dlp, .5 * s_ ** 2 * x1 - x1 * log(x1) / r_, 1e-8)
zz, ww = np.polynomial.hermite_e.hermegauss(40); ww = ww / ww.sum(); ok('square weights', [ww @ (4 * (1 + zz) ** 2) - 4, ww @ ((1 + zz) ** 4 * zz ** 2) - 4, ww @ ((1 + zz) ** 2 * zz)], [4, 30, 2], 1e-8)
ok('step weights', [.5 - st.norm.pdf(0) ** 2, st.norm.pdf(0) / .02, (2 * st.norm.cdf(.01) - 1) / 4e-4 - ((2 * st.norm.cdf(.01) - 1) / .02) ** 2], [.341, 19.9, 19.8], 6e-2)
lm, si, T_ = .8, .9, 1.4; B = rng.standard_normal((40000, 200)) * sqrt(T_ / 200); tt = (np.arange(200) + .5) * T_ / 200; XT = exp(-lm * T_) * .3 + si * B @ np.exp(-lm * (T_ - tt)); wt = B @ np.exp(-lm * tt) / (si * T_)
sd = si * sqrt((1 - exp(-2 * lm * T_)) / (2 * lm)); ok('weight for a step', ((XT > .2) * wt).mean(), st.norm.pdf(.2, exp(-lm * T_) * .3, sd) * exp(-lm * T_), 1.2e-2)
e1, e2 = lambda x: sqrt(2 / pi) * sin(x), lambda x: sqrt(2 / pi) * sin(2 * x); v1, v2 = (1 - exp(-1)) / 2, (1 - exp(-4)) / 8
ok('two modes', [exp(-.5) * e1(pi / 2), v1 * e1(pi / 2) ** 2, exp(-.5) * e1(pi / 4), v1 * e1(pi / 4) ** 2 + v2 * e2(pi / 4) ** 2], [.484, .201, .342, .179], 6e-4)
ok('energies', [sum(1 / (2 * k * k) for k in range(1, K + 1)) for K in (1, 2, 10)], [.5, .625, .775], 5e-4); ok('tail', 0, max(0, pi ** 2 / 12 - sum(1 / (2 * k * k) for k in range(1, 101)) - 1 / 200), 0)
# ---- Module 50, long contexts
sm = lambda z: np.exp(z - z.max()) / np.exp(z - z.max()).sum(); D = lambda p: np.log(p).std()
z = np.array([2., 1, 0]); ok('softmax', np.append(sm(z), D(sm(z))), [.665, .245, .090, .816], 6e-4); ok('softmax 2', np.append(sm(2 * z), D(sm(2 * z))), [.867, .117, .016, 1.633], 6e-4)
ok('copies', [D(sm(np.tile(z, 100))), sm(np.tile(z, 100)).max()], [D(sm(z)), sm(z).max() / 100])
bd = lambda b, m: b * sqrt(2 * log(m)) - log(m); nd = lambda c, m: (log(m) + log(c)) / sqrt(2 * log(m)); ok('bound', [exp(bd(1, 1e3)), exp(bd(1, 1e6)) * 1e4, nd(.5, 1e3), nd(.5, 1e6)], [.041, 1.9, 1.67, 2.50], 6e-2)
Z = rng.standard_normal((4000, 1000)); lm_ = Z.max(1) - np.log(np.exp(Z).sum(1)); ok('bound holds', 0, max(0, lm_.mean() - bd(1, 1000)), 0)
q_ = rng.standard_normal((20000, 8)) * 1.3; s2_ = .7 ** 2 * (q_ ** 2).sum(1) / 8; ok('Gaussian query', s2_.mean(), 1.3 ** 2 * .7 ** 2, 2e-2)
m = 50; s0 = log(m - 1); p0 = sm(np.append(s0, np.zeros(m - 1))); ok('one relevant token', [p0[0], D(p0)], [.5, sqrt(m - 1) / m * s0])
# ---- Module 71, one binary signal
al, sg2 = exp(-1), 1 - exp(-2); ok('signal', [al, sg2, tanh(al / sg2), (1 + tanh(al / sg2)) / 2], [.368, .865, .402, .70], 1.3e-3)
Fm = lambda x, t: .5 * st.norm.cdf((x - exp(-t / 2)) / sqrt(1 - exp(-t))) + .5 * st.norm.cdf((x + exp(-t / 2)) / sqrt(1 - exp(-t)))
from scipy.optimize import brentq
ok('quantile', [Fm(1, 2), brentq(lambda x: Fm(x, .01) - Fm(1, 2), .5, 1.5)], [.840, 1.042], 8e-4); ok('early stop', sqrt((1 - exp(-.005)) ** 2 + 1 - exp(-.01)), .0999, 5e-5)
def sampler(n_, seed):
    ts = np.exp(np.linspace(log(2), log(.01), n_ + 1)); g_ = np.random.default_rng(seed); y = np.ones(20000); x = 1.
    s = lambda y, t: (exp(-t / 2) * np.tanh(exp(-t / 2) * y / (1 - exp(-t))) - y) / (1 - exp(-t))
    for i in range(n_):
        t = ts[i]; h = t - ts[i + 1]; y = y + (y / 2 + s(y, t)) * h + sqrt(h) * g_.standard_normal(20000); x = x + (x / 2 + s(x, t) / 2) * h
    return (y < 0).mean(), x
a_, b_ = sampler(600, 1); ok('two samplers', [a_, b_], [.291, 1.042], 6e-4)
y0, t0 = .7, .9; dn = lambda y: .5 * st.norm.pdf(y, exp(-t0 / 2), sqrt(1 - exp(-t0))) + .5 * st.norm.pdf(y, -exp(-t0 / 2), sqrt(1 - exp(-t0))); m0 = tanh(exp(-t0 / 2) * y0 / (1 - exp(-t0)))
ok('score of the signal', (log(dn(y0 + 1e-6)) - log(dn(y0 - 1e-6))) / 2e-6, (exp(-t0 / 2) * m0 - y0) / (1 - exp(-t0)), 1e-6)
print('%d checks, %s' % (n, 'ALL OK' if not bad else '%d FAILED' % bad)); raise SystemExit(bool(bad))
