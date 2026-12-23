"""Module L8: Laplacians, missing labels, cuts, stationary distributions, mixing, and every number of the new examples and problems."""
import numpy as np
from itertools import combinations
from math import *
rng = np.random.default_rng(8); n_ok = 0


def ok(name, cond):
    global n_ok
    assert cond, name; n_ok += 1


lap = lambda W: np.diag(W.sum(1)) - W
def graph(n, p):
    W = np.triu(rng.random((n, n)) * (rng.random((n, n)) < p), 1); return W + W.T
def comps(W):
    n = len(W); c = list(range(n))
    for i in range(n):
        for j in range(n):
            if W[i, j] > 0: a, b = c[i], c[j]; c = [a if x == b else x for x in c]
    return c
for _ in range(200):
    n = rng.integers(3, 8); W = graph(n, .4); L = lap(W); c = comps(W); k = len(set(c)); B = np.array([sqrt(W[i, j]) * (np.eye(n)[i] - np.eye(n)[j]) for i in range(n) for j in range(i) if W[i, j] > 0]).reshape(-1, n)
    ok('gram', np.allclose(B.T @ B, L)); mu = np.linalg.eigvalsh(L); ok('components', (mu < 1e-10).sum() == k and np.linalg.matrix_rank(L, tol=1e-9) == n - k and len(B) >= n - k)
    K = [c.index(v) for v in set(c)] + [int(rng.integers(n))]; K = sorted(set(K)); F = [i for i in range(n) if i not in K]; y = rng.normal(size=len(K)); x = np.zeros(n); x[K] = y
    if F:
        x[F] = np.linalg.solve(L[np.ix_(F, F)], -L[np.ix_(F, K)] @ y); d = W.sum(1); ok('average', np.allclose(x[F], (W @ x)[F] / d[F])); ok('range', x.min() >= y.min() - 1e-9 and x.max() <= y.max() + 1e-9)
        for _k in range(3): z = x.copy(); z[F] += rng.normal(size=len(F)); ok('minimum', z @ L @ z >= x @ L @ x - 1e-9)
    lab = rng.integers(0, 3, n); parts = [np.flatnonzero(lab == a) for a in set(lab)]; ok('k parts', mu[:len(parts)].sum() <= sum(W[np.ix_(p, np.setdiff1d(range(n), p))].sum() / len(p) for p in parts) + 1e-9)
    a, b = rng.choice(n, 2, replace=False); W2 = W.copy(); W2[a, b] += .7; W2[b, a] += .7; mu2 = np.linalg.eigvalsh(lap(W2)); ok('one more edge', (mu2 >= mu - 1e-9).all() and abs(mu2.sum() - mu.sum() - 1.4) < 1e-9)
    P = rng.random((n, n)) * (rng.random((n, n)) < .6) + .01; P /= P.sum(1, keepdims=True); m = np.zeros(n); m[0] = 1; avg = sum(m @ np.linalg.matrix_power(P, t) for t in range(400)) / 400; ok('average is almost stationary', np.abs(avg @ P - avg).max() <= 1 / 400 + 1e-12)
# worked example and figure: two triangles
W = np.zeros((6, 6))
for a, b in ((0, 1), (0, 2), (1, 2), (3, 4), (3, 5), (4, 5), (2, 3)): W[a, b] = W[b, a] = 1
L = lap(W); mu, U = np.linalg.eigh(L); ok('fiedler', abs(mu[1] - .438) < 5e-4 and np.allclose(U[:, 1] / U[0, 1], [1, 1, .562, -.562, -1, -1], atol=1e-3)); F = [1, 2, 3, 4]; ok('labels', np.allclose(np.linalg.solve(L[np.ix_(F, F)], -L[np.ix_(F, [0, 5])] @ [0, 1]), np.array([1, 2, 5, 6]) / 7))
d = W.sum(1); P = W / d[:, None]; pi_ = d / 14; ok('walk', np.allclose(pi_ @ P, pi_) and np.allclose(P, np.eye(6) - L / d[:, None]))
ok('L8.1', np.allclose(np.linalg.solve([[3, -2], [-2, 3]], [0, 1]), [.4, .6]) and abs(.16 + 2 * .04 + .16 - .4) < 1e-12)
Pp = np.array([[0, .5, .5], [0, 0, 1], [1, 0, 0]]); G = .5 * Pp + 1 / 6; p = np.array([14, 10, 15]) / 39; ok('L8.4', np.allclose(p @ G, p) and abs(p[0] * G[0, 1] - p[1] * G[1, 0]) > .05)
for s in range(3):
    m = np.eye(3)[s]
    for t in range(12): ok('rate', np.abs(m - p).sum() <= 2.**(1 - t) + 1e-12); m = m @ G
P2 = np.array([[.9, .1], [.3, .7]]); run = [(np.array([1., 0]) @ np.linalg.matrix_power(P2, t))[0] for t in (1, 2, 3, 4)]; brk = [(np.array([0, 1.]) @ np.linalg.matrix_power(P2, t))[0] for t in (1, 2, 3)]; ok('machine', np.allclose(run, [.9, .84, .804, .7824]) and np.allclose(brk, [.3, .48, .588]))
n = 10; Pc = .5 * np.eye(n) + .25 * (np.roll(np.eye(n), 1, 1) + np.roll(np.eye(n), -1, 1)); y = lambda v: 20 + (.5 - log10(v)) * 55; lam = .5 + .5 * cos(pi / 5)
for t, a, b in ((0, 21.3, 21.3), (10, 63.2, 45.2), (20, 87.2, 69.2), (30, 111.1, 93.2), (40, 135.1, 117.2), (50, 159.1, 141.1), (60, 183.1, 165.1)): q = np.linalg.matrix_power(Pc, t)[0]; e = sqrt(((q * n - 1)**2).mean()); ok('figure %d' % t, abs(y(e) - a) < .15 and abs(y(3 * lam**t) - b) < .15)
ok('threshold', abs(y(.01) - 157.5) < .1)
print('module L8: %d checks, ALL OK' % n_ok)
