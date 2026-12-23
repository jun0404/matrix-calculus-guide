#!/usr/bin/env python3
"""Numerical tests of the statements in course/openings and course/core. Random instances, fixed seed. Run directly."""
import numpy as np, math, sys
from numpy.linalg import norm, inv, eigh, svd, slogdet
rng = np.random.default_rng(20261224); ok = fail = 0
def chk(name, cond):
    global ok, fail
    if cond: ok += 1
    else: fail += 1; print('  FAIL', name)
near = lambda a, b, t=1e-8: np.max(np.abs(np.asarray(a) - np.asarray(b))) <= t
sym = lambda A: (A + A.T) / 2
def spd(n): B = rng.normal(size=(n, n)); return B @ B.T + .3 * np.eye(n)
def fun(A, f): w, V = eigh(A); return V @ np.diag(f(w)) @ V.T
op = lambda A: norm(A, 2)
# m3: every operator on matrices is a sum of E_ai X B_ai
m, n, p, q = 3, 4, 2, 5; C = rng.normal(size=(m, n, p, q)); X = rng.normal(size=(m, n)); L = np.einsum('ijab,ij->ab', C, X); S = np.zeros((p, q))
for a in range(p):
    for i in range(m):
        E = np.zeros((p, m)); E[a, i] = 1; S += E @ X @ C[i, :, a, :]
chk('m3 allops', near(S, L))
# m7: inverse bound
for _ in range(50):
    A = rng.normal(size=(4, 4)) + 3 * np.eye(4); H = rng.normal(size=(4, 4)); H *= .5 / op(inv(A)) / op(H)
    chk('m7 open', op(inv(A + H) - inv(A)) <= op(inv(A)) ** 2 * op(H) / (1 - op(inv(A)) * op(H)) + 1e-12)
# m13: solution of (A - lam) x = b
A = sym(rng.normal(size=(5, 5))); w, V = eigh(A); q0 = V[:, 2]; b = rng.normal(size=5); b -= q0 * (q0 @ b)
x = sum((V[:, j] @ b) / (w[j] - w[2]) * V[:, j] for j in range(5) if j != 2); chk('m13 pinv', near((A - w[2] * np.eye(5)) @ x, b) and abs(x @ q0) < 1e-10)
# acc: Chebyshev rate
for k in (4., 100.):
    z0 = (k + 1) / (k - 1); u = (math.sqrt(k) + 1) / (math.sqrt(k) - 1); chk('acc z0', near(z0, (u + 1 / u) / 2))
    T = [1, z0]; [T.append(2 * z0 * T[-1] - T[-2]) for _ in range(10)]; chk('acc T', near(T[7], (u ** 7 + u ** -7) / 2, 1e-6))
# ls: Gauss-Markov
X = rng.normal(size=(8, 3)); B0 = inv(X.T @ X) @ X.T
for _ in range(20):
    D = rng.normal(size=(3, 8)); D -= D @ X @ B0; B = B0 + D; chk('gauss-markov', near(B @ X, np.eye(3)) and eigh(B @ B.T - B0 @ B0.T)[0].min() > -1e-10)
# mm-lmm: exchangeable covariance
s2, t2, n = 1.7, .6, 6; V = s2 * np.eye(n) + t2 * np.ones((n, n)); chk('exch inverse', near(inv(V), (np.eye(n) - t2 / (s2 + n * t2) * np.ones((n, n))) / s2)); chk('exch det', near(np.linalg.det(V), s2 ** (n - 1) * (s2 + n * t2), 1e-6))
rho = t2 / (t2 + s2); chk('group mean', near(V.sum() / n ** 2, (s2 + t2) / n * (1 + (n - 1) * rho)))
# rmt-mp: rank one update, variance of a quadratic form
A = spd(5); x = rng.normal(size=5); d = np.trace(inv(A)) - np.trace(inv(A + np.outer(x, x))); chk('rank1 trace', 0 <= d <= 1 / eigh(A)[0].min()); chk('rank1 vec', near(inv(A + np.outer(x, x)) @ x, inv(A) @ x / (1 + x @ inv(A) @ x)))
M = sym(rng.normal(size=(4, 4))); Z = rng.normal(size=(400000, 4)); v = np.einsum('ti,ij,tj->t', Z, M, Z); chk('quadform var', abs(v.var() - 2 * norm(M) ** 2) < .05 * norm(M) ** 2)
# lt-rd: three distances between directions
for _ in range(30):
    u, v = [a / norm(a) for a in rng.normal(size=(2, 4))]; c = abs(u @ v); s = math.sqrt(1 - c * c); P = np.outer(u, u) - np.outer(v, v)
    chk('angles', near(norm(P), math.sqrt(2) * s) and near(op(P), s) and near(min(norm(u - v), norm(u + v)), 2 * math.sin(math.acos(c) / 2)) and min(norm(u - v), norm(u + v)) <= math.sqrt(2) * s + 1e-12)
# dl-attn: softmax Jacobian
mx = 0
for _ in range(2000):
    p = np.exp(rng.normal(size=5) * 6); p /= p.sum(); J = np.diag(p) - np.outer(p, p); mx = max(mx, op(J)); chk('softmax J', eigh(J)[0].min() > -1e-12 and op(J) <= .5 + 1e-12)
# et-kern: gradient descent with a fixed kernel
F = rng.normal(size=(7, 4)); K = F[:4] @ F[:4].T; kx = F[4:] @ F[:4].T; z = np.zeros(7); y = rng.normal(size=4); eta = 1.5 / op(K)
for _ in range(400000):
    z = z - eta * (F @ F[:4].T) @ (z[:4] - y)
    if norm(z[:4] - y) < 1e-12: break
chk('kernel machine', near(z[4:], kx @ inv(K) @ y, 1e-5))
# et-gauss: cumulants of a normalized sum of signs
n = 12; w = np.array([[1 if (i >> j) & 1 else -1 for j in range(n)] for i in range(2 ** n)]).sum(1) / math.sqrt(n); chk('cumulant', near((w ** 4).mean() - 3 * (w ** 2).mean() ** 2, -2 / n))
# sp-ml: score of a two point law
al, sg = .6, .8; g = lambda x: np.log(np.exp(-(x - al) ** 2 / 2 / sg ** 2) + np.exp(-(x + al) ** 2 / 2 / sg ** 2)); x = .37; h = 1e-5
chk('score', near((g(x + h) - g(x - h)) / 2 / h, (al * math.tanh(al * x / sg ** 2) - x) / sg ** 2, 1e-7))
# fr-index: Hermite and correlated Gaussians
t, wt = np.polynomial.hermite_e.hermegauss(40); wt = wt / wt.sum(); He = lambda k, z: np.polynomial.hermite_e.hermeval(z, [0] * k + [1]); r = .3
E2 = lambda f, g: sum(wt[i] * wt[j] * f(t[i]) * g(r * t[i] + math.sqrt(1 - r * r) * t[j]) for i in range(40) for j in range(40))
chk('hermite', near(E2(lambda z: He(3, z), lambda z: He(3, z)), r ** 3 * 6, 1e-6) and abs(E2(lambda z: He(2, z), lambda z: He(3, z))) < 1e-8)
# fr-other: contamination, optimal design
mu = .3; grid = np.linspace(-8, 8, 200001); dx = grid[1] - grid[0]; p1 = np.exp(-grid ** 2 / 2) / math.sqrt(2 * math.pi); p2 = np.exp(-(grid - mu) ** 2 / 2) / math.sqrt(2 * math.pi)
tv = np.maximum(p2 - p1, 0).sum() * dx; ep = tv / (1 + tv); chk('contamination', near((1 - ep) * p1 + ep * np.maximum(p2 - p1, 0) / tv, (1 - ep) * np.maximum(p1, p2), 1e-10)); chk('contamination size', abs(mu / ep - 2.5) < .5)
Am = rng.normal(size=(12, 3)); pr = np.ones(12) / 12
for _ in range(20000): pr = pr * np.einsum('ij,jk,ik->i', Am, inv(Am.T @ (pr[:, None] * Am)), Am) / 3
chk('design', near(np.einsum('ij,jk,ik->i', Am, inv(Am.T @ (pr[:, None] * Am)), Am).max(), 3, 1e-2))
# fr-scaling: exponent
r = lambda T, a=1.5, b=1.75: (np.arange(1, 2000001.) ** -b * np.exp(-2 * np.arange(1, 2000001.) ** -a * T)).sum() + 2000000 ** -(b - 1) / (b - 1)
chk('power law', abs(math.log(r(1e4) / r(4e4)) / math.log(4) - .5) < .01)
# fr-diff: probability flow
v = lambda s: 1 + 3 * math.exp(-2 * s); x, T, N = 1., 2., 20000
for k in range(N): s = T - k * T / N; x -= T / N * (-x + x / v(s))
chk('flow map', abs(x - math.sqrt(v(0) / v(T))) < 1e-3)
# fr-asym: random design risk
n, d = 40, 16; chk('ols risk', abs(np.mean([np.trace(inv((lambda X: X.T @ X)(rng.normal(size=(n, d))))) for _ in range(4000)]) - d / (n - d - 1)) < .02)
# sp-samp: autocorrelation time of an AR(1) chain
# mp-joint: minibatch without replacement
a = rng.normal(size=7); a -= a.mean(); s2 = (a ** 2).mean(); c = np.mean([a[i] * a[j] for i in range(7) for j in range(7) if i != j]); chk('minibatch cov', near(c, -s2 / 6))
# m9: Euler on the check of the iteration, conc: Bernoulli rate
chk('bernoulli rate', near(max(l * .75 - math.log(.5 + .5 * math.exp(l)) for l in np.linspace(0, 5, 500001)), .75 * math.log(1.5) + .25 * math.log(.5), 1e-9))
# mcon: dilation, cosh bound
B = rng.normal(size=(3, 2)); H = np.block([[np.zeros((3, 3)), B], [B.T, np.zeros((2, 2))]]); chk('dilation', near(eigh(H)[0].max(), op(B)))
A = sym(rng.normal(size=(3, 3))); chk('cosh', eigh(fun(A, lambda w: np.exp(w ** 2 / 2)) - fun(A, np.cosh))[0].min() > -1e-10)
# fr-step: best two steps
mu, Lc = .1, 1.; z0 = (Lc + mu) / (Lc - mu); a1, a2 = [1 / ((Lc + mu) / 2 + s * (Lc - mu) / 2 / math.sqrt(2)) for s in (1, -1)]; lam = np.linspace(mu, Lc, 100001)
chk('two steps', near(np.abs((1 - a1 * lam) * (1 - a2 * lam)).max(), 1 / (2 * z0 * z0 - 1), 1e-9)); chk('two steps optimal', min(np.abs((1 - s * lam[::50]) * (1 - t_ * lam[::50])).max() for s in np.linspace(.5, 6, 111) for t_ in np.linspace(.5, 6, 111)) >= 1 / (2 * z0 * z0 - 1) - 1e-3)
# lieb: scalar joint convexity
fsc = lambda a, b: a * math.log(a / b) - a + b
for _ in range(200):
    a, b, c, d = rng.uniform(.01, 5, 4); chk('perspective', fsc(a + c, b + d) <= fsc(a, b) + fsc(c, d) + 1e-12)
print('openings: %d checks pass, %d fail' % (ok, fail)); sys.exit(1 if fail else 0)
