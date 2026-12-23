"""Numbers in the drills of the probability modules M1 to M9 and in the openings of Modules 0 and 1, recomputed."""
import numpy as np
from math import *
from scipy import integrate, stats
rng = np.random.default_rng(7); n_ok = 0


def ok(name, a, b, tol=1e-3):
    global n_ok
    assert np.allclose(a, b, atol=tol), (name, a, b); n_ok += 1


q = lambda f, a, b: integrate.quad(f, a, b)[0]
# M2, M3
ok('m2d2', [2 * sum(9.0**-j for j in range(1, 60)), 2 * sum(3.0**-k for k in range(4, 90))], [1 / 4, 1 / 27])
ok('m3d1', 3 * 2 + 5 * 3, 21); ok('m3d2', q(lambda x: floor(4 * x) / 4, 0, 1), 3 / 8, 2e-3)
ok('m3d3', sum(2.0**-k for k in range(1, 80, 2)), 2 / 3); ok('m3d5', sum(2.0**-n / n for n in range(1, 80)), log(2))
ok('m3d9', [q(lambda u: u * u, 0, 1), q(lambda y: sqrt(y) / 2, 0, 1)], [1 / 3, 1 / 3])
ok('m3d10', [q(lambda x: x / 3, 0, 2), q(lambda x: x * x / 3, 0, 2) - 4 / 9], [2 / 3, 4 / 9])
ok('m3d11', sum(2.0**(-k / 2) for k in range(1, 200)), 2.414)
A = np.array([[1, -1], [1, 1]]); ok('m3d13', A @ np.array([[2, 1], [1, 2]]) @ A.T, [[2, 0], [0, 6]])
# M5
ok('m5d1', integrate.dblquad(lambda y, x: x * y * y, 0, 1, 0, 2)[0], 4 / 3)
ok('m5d11', [.5 * .25, .5 + q(lambda x: 1 / (2 * x), .5, 1)], [1 / 8, .8466]); ok('m5d7', 5 * 5 - 4, 21)
ok('m5d10', q(lambda x: exp(-x) * exp(-(2 - x)), 0, 2), 2 * exp(-2))
ok('m5d14', q(lambda s: s * exp(-s * s / 2), 1.3, 40), exp(-1.3**2 / 2))
# M6
ok('m6d2', 2.0**(1 - 11) < .001 < 2.0**(1 - 10), True); ok('m6d6', (4e-8 + 5e-4) / .01, .05); ok('m6d8', sum(4.0**-k for k in range(1, 60)), 1 / 3)
ok('m6d10', (1 - 1.7 / 1e6)**1e6, exp(-1.7))
# M7
ok('m7d2', np.linalg.solve([[1, .5], [.5, 1 / 3]], [1 / 3, 1 / 4]), [-1 / 6, 1])
ok('m7d7', q(lambda x: .75 * x**-.5 * 2 * x, 0, 1), 1)
kl = lambda a, b: a * log(a / b) + (1 - a) * log((1 - a) / (1 - b)); ok('m7d8', [kl(.9, .5), kl(.5, .9)], [.3681, .5108])
ok('m7d11', .5 * (.4**2 + 1.6**2), 1.36); ok('m7d13', [stats.norm.sf(4), 1 / sqrt(1e6 * stats.norm.sf(4))], [3.167e-5, .1777])
# M8
ok('m8d2', [1.8 / .4, 3.2 / .6, 1.8 + 3.2], [4.5, 16 / 3, .1 * 3 + .3 * 5 + .4 * 8]); ok('m8d3', 24 / 31, .774)
ok('m8d9', (1 / 3 + 3) / 2 + 4, 17 / 3); ok('m8d10', 5 / 3 + .5, 2.1667); ok('m8d11', .0095 / .059, .161)
ok('m8d12', [q(lambda p: p**3 * (1 - p), 0, 1), 20 * q(lambda p: p**4 * (1 - p), 0, 1)], [1 / 20, 2 / 3])
ok('m8d13', [tanh(.5), tanh(-1)], [.4621, -.7616]); ok('m8d14', q(lambda y: y * (.3 + y) / .8, 0, 1), 2.9 / 4.8)
# M9
for n, p in ((7, .3), (20, .8)):
    B = lambda f: sum(f(k / n) * comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1))
    ok('m9d3', [B(lambda x: x), B(lambda x: x * x)], [p, p * p + p * (1 - p) / n], 1e-12)
ok('m9d2', .25 / (12500 * .0004), .05); ok('m9d9', 1.96 * 3 / 20, .294); ok('m9d10', stats.norm.sf(1), .1587)
ok('m9d11', sqrt(8.5 / 64), .364); ok('m9d12', sqrt(3) * e**2, 12.80, 5e-3); ok('m9d13', .25 + 2.25, 2.5)
ok('m9d6', .5 * q(lambda x: cos(1.7 * x), -1, 1), sin(1.7) / 1.7)
# Bernstein polynomials converge uniformly within the bound eps + M/(2 n delta^2)
f = lambda x: np.abs(x - .4); P = np.linspace(0, 1, 101)
for n in (50, 400):
    k = np.arange(n + 1); B = stats.binom.pmf(k[None, :], n, P[:, None]) @ f(k / n); err = np.abs(B - f(P)).max(); d = .1
    assert err <= d + .6 / (2 * n * d * d); n_ok += 1
# strong law without a second moment: averages of the variable of drill d4 approach 3
X = 2.0**rng.geometric(.75, 4_000_000); ok('m9d4 mean', X.mean(), 3, .05)
# opening of Module 1: angles, transfers, Horn, stationary laws
for t in range(200):
    n, k = 7, 3
    V, W = (np.linalg.qr(rng.normal(size=(n, n)))[0] for _ in 'ab'); Wp = W[:, k:]; W = W[:, :k]; V = V[:, :k]
    c = np.linalg.svd(W.T @ V, compute_uv=False); s = np.linalg.svd(Wp.T @ V, compute_uv=False)
    ok('sin', np.sort(np.sqrt(np.maximum(0, 1 - c**2))), np.sort(s)[-k:], 1e-9)
    # transfers: from a sorted y reach a sorted x that it majorizes, and rotate a diagonal matrix along the way
    y = np.sort(rng.normal(size=n))[::-1]; D = np.zeros((n, n)); w = rng.dirichlet(np.ones(5))
    for a in w: D += a * np.eye(n)[rng.permutation(n)]
    x = np.sort(D @ y)[::-1]; M = np.diag(y); z = y.copy(); steps = 0
    while np.abs(z - x).max() > 1e-10:
        j = np.where(x > z + 1e-11)[0][0]; i = np.where(x[:j] < z[:j] - 1e-11)[0][-1]
        dl = min(z[i] - x[i], x[j] - z[j]); tt = dl / (z[i] - z[j]); goal = z[i] - dl
        lo, hi = 0.0, pi / 2                                             # intermediate value theorem by bisection
        g = lambda ph: cos(ph)**2 * M[i, i] + sin(ph)**2 * M[j, j] - 2 * cos(ph) * sin(ph) * M[i, j] - goal
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if g(mid) > 0 else (lo, mid)
        G = np.eye(n); G[i, i] = G[j, j] = cos(lo); G[i, j] = -sin(lo); G[j, i] = sin(lo); M = G @ M @ G.T
        z[i] -= dl; z[j] += dl; steps += 1; assert steps <= n and 0 <= tt < 1 and (np.diff(z) <= 1e-9).all()
    ok('horn', [np.abs(np.diag(M) - x).max(), np.abs(np.sort(np.linalg.eigvalsh(M))[::-1] - y).max()], [0, 0], 1e-8)
    Q = rng.dirichlet(np.ones(4), size=4); mu = np.array([1., 0, 0, 0]); avg = np.zeros(4)
    for _ in range(4000): avg += mu / 4000; mu = mu @ Q
    ok('stationary', avg @ Q, avg, 1e-3)
# Module 0: derivative of the square of a matrix
X, H = rng.normal(size=(2, 4, 4)); h = 1e-6; ok('X^2', ((X + h * H) @ (X + h * H) - X @ X) / h, X @ H + H @ X, 1e-4)
print('drills and new openings: %d checks, ALL OK' % n_ok)
