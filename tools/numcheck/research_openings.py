"""Numbers and limits in the openings of Modules 72, 87, 89 and 90, recomputed."""
import numpy as np
from math import *
from scipy.stats import chi2, norm
rng = np.random.default_rng(1)


def ok(name, a, b, tol):
    assert abs(a - b) <= tol, (name, a, b); print('  ok', name, round(a, 4))


ok('72 total variation', 2 * norm.cdf(.5) - 1, .3829, 1e-3); assert 2 * norm.cdf(.5) - 1 <= 1 / sqrt(2 * pi) < .4
ok('90 one-hot limit', exp(-2) * sum(2.0**k / (k * factorial(k)) for k in range(1, 60)), .499, 1e-3)
r = []
for t in range(2000):
    X = rng.normal(size=(200, 100)); r.append((np.linalg.solve(X.T @ X, X.T @ rng.normal(size=200))**2).sum())
ok('90 Gaussian design', np.mean(r), 100 / 99, .02)
n, d, r = 2000, 1000, []
for t in range(400):
    J = rng.integers(0, d, n); N = np.bincount(J, minlength=d); s = np.bincount(J, weights=rng.normal(size=n), minlength=d); m = N > 0
    r.append(((s[m] / N[m])**2).sum() / d)
ok('90 one-hot design', np.mean(r), .499, .01)
for d, want, tol in ((100, .05, .01), (400, 0, .001)):
    w = .5; X = sqrt(2) + rng.normal(size=(40000, d)); D = ((w * X - sqrt(2))**2).sum(1)
    ok('89 coverage at dimension %d' % d, (D <= w * chi2.ppf(.95, d)).mean(), want, tol)
# 87: the bound with 1/(2 gamma T) holds for any comparison point, the one with L fails for small steps
L, x0 = 2.0, 1.0; f = lambda x: L / 2 * x * x
for g in (.5, .1, .01):
    x = x0
    for T in range(1, 30):
        x -= g * L * x
        for z in (0., .3, -1., 2.): assert f(x) - f(z) <= (x0 - z)**2 / (2 * g * T) + 1e-12
        if g == .01 and T == 2: assert f(x) - 0 > L * x0**2 / (2 * T)
# 90, part 3: the two ridge problems agree when the penalties satisfy lambda_A = lambda_B d/n
n, d, lb = 40, 15, .7; XA = rng.normal(size=(n, d)); y = rng.normal(size=n); XB = XA / sqrt(d)
wA = np.linalg.solve(XA.T @ XA / n + lb * d / n * np.eye(d), XA.T @ y / n); wB = np.linalg.solve(XB.T @ XB + lb * np.eye(d), XB.T @ y)
assert np.allclose(wB, sqrt(d) * wA) and np.allclose(XA @ wA, XB @ wB)
print('research openings: ALL OK')
