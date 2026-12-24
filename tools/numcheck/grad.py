"""Numerical checks of the graduate modules G2 to G12: every number and every formula that can be tested by computer."""
import math, sys, itertools
import numpy as np
from math import sqrt, log, exp, pi, erf
bad = 0; rng = np.random.default_rng(5); Phi = lambda x: .5 * (1 + erf(x / sqrt(2)))
def ok(n, a, b, tol=1e-6):
    global bad
    g = bool(np.allclose(a, b, atol=tol, rtol=0)); bad += not g; print(('ok   ' if g else 'FAIL ') + n, np.round(np.asarray(a, float), 6).tolist() if np.size(a) < 6 else '', '' if g else b)
def le(n, a, b):
    global bad
    g = bool(np.all(np.asarray(a) <= np.asarray(b) + 1e-12)); bad += not g; print(('ok   ' if g else 'FAIL ') + n, a if np.size(a) < 4 else '', '<=', b if np.size(b) < 4 else '')
quad = lambda f, a, b, n=200001: float(np.trapezoid(f(np.linspace(a, b, n)), np.linspace(a, b, n)))
# ---- G2
n = 2000; t = (np.arange(n) + .5) / n; ev = np.sort(np.linalg.eigvalsh(np.minimum.outer(t, t) / n))[::-1]
ok('G2 Brownian eigenvalues', ev[:4], [1 / ((j - .5) ** 2 * pi ** 2) for j in range(1, 5)], 1e-4)
k = np.arange(1, 4000001); lam = 1e-6; ok('G2 ridge residual', sum((lam * k / (1 + lam * k ** 2.0)) ** 2) / sqrt(lam), pi / 4, 1e-3)
m = 400; dev = []
for _ in range(60):
    x = rng.random(m); e = np.sort(np.linalg.eigvalsh(np.minimum.outer(x, x) / m))[::-1]; dev.append(np.max(np.abs(e[:50] - 1 / ((np.arange(1, 51) - .5) ** 2 * pi ** 2))))
le('G2 eigenvalue bound', np.mean(dev), 1 / sqrt(m)); s = np.linspace(1e-6, 1, 100000); le('G2 example without minimizer', 1, (1 + 5 * s - s * s).min())
f = lambda t: np.abs(sqrt(2) * np.sin(2 * pi * 5 * t)); ok('G2 mean of |sin|', quad(f, 0, 1), 2 * sqrt(2) / pi, 1e-5)
# ---- G3
ok('G3 assessment', [2 * Phi(.5) - 1, sqrt(11) - 1, 1 - (1 - 1e-7) ** 50000], [.382925, 2.316625, .004988], 1e-6)
# ---- G4
def fast(B, L, n):  # largest r with r <= sqrt(2 B r L/n) + 4L/(3n)
    a = sqrt(2 * B * L / n); c = 4 * L / (3 * n); return ((a + sqrt(a * a + 4 * c)) / 2) ** 2
for B, L, n in ((1, 3, 100), (2, 7.6, 1e4), (50, 10, 1e3)): le('G4 solved inequality', fast(B, L, n), (2 * B + 8 / 3) * L / n)
ok('G4 drills', [(4 + 8 / 3) * log(2000) / 1e4, sqrt(2 * log(4000) / 1e4), (4 / 16000) ** (1 / 3)], [.005067, .040729, .062996], 1e-5)
n, d, sig = 60, 5, 1.3; X = np.linalg.qr(rng.normal(size=(n, d)))[0]; r = 2 * sig * sqrt(d / n); T = [np.sum((X.T @ (sig * rng.normal(size=n))) ** 2) / n for _ in range(20000)]
ok('G4 linear class, exact risk', np.mean(T), sig ** 2 * d / n, .004); le('G4 bound', np.mean(T), 2 * r * r + 4 * sig ** 2 / n)
P = [abs(Phi(-1) - .16)]; le('G4 slow example', P[0], .002)
nn = 10001; g = 1 / (2 * sqrt(nn)); ok('G4 error probability', np.mean(rng.binomial(nn, .5 + g, 400000) < nn / 2), Phi(-1), .004)
k = 40; n = 4000; ok('G4 cells', np.mean([.5 * np.abs(np.bincount(rng.integers(0, k, n), minlength=k) / n - 1 / k).sum() for _ in range(2000)]) <= .5 * sqrt(k / n), 1)
# ---- G5
ok('G5 uniform end point', (1 - 1.7 / 1e6) ** 1e6, exp(-1.7), 1e-5); ok('G5 boundary critical value', .5 * 2 * (1 - Phi(sqrt(2.706))), .05, 1e-4)
th, u = 0, 1e-3; H = quad(lambda x: (np.sqrt(.5 * np.exp(-np.abs(x - u))) - np.sqrt(.5 * np.exp(-np.abs(x)))) ** 2, -40, 40, 8000001); ok('G5 Laplace Hellinger / u^2', H / u ** 2, .25, 2e-3)
ok('G5 mixture information', quad(lambda x: np.exp(2 * x - 1) * np.exp(-x * x / 2) / sqrt(2 * pi), -12, 14) - 1, math.e - 1, 1e-6)
ok('G5 local power', Phi(.355), .6387, 1e-3); ok('G5 drill', 20 ** (1 / 20), 1.1616, 1e-3)
a = 1.5; n = 20000; b = (n / math.gamma(a + 1)) ** (1 / a); M = np.array([rng.gamma(a, size=n).min() for _ in range(4000)]) * b; ok('G5 Weibull limit', np.mean(M > .8), exp(-.8 ** a), .025)
# ---- G6
med = np.median(rng.exponential(size=(20000, 401)), axis=1); ok('G6 median of exponential, standard error', med.std(), 1 / sqrt(401), .0015)
n = 20001; y = []
for _ in range(1500):
    v = rng.random(n) - .5; x = np.cbrt(v / 4); y.append(np.median(x))
ok('G6 flat point, n^(-1/6)', np.mean(np.array(y) * n ** (1 / 6) <= .4), Phi(8 * .4 ** 3), .04)
N = 200000; sa, se, th0 = 1.0, 2.0, 5.0; A = rng.normal(0, sa, N); D = A[:, None] + rng.normal(0, se, (N, 2)); Y = th0 * D + rng.normal(size=(N, 2))
row = np.sum(D[:, 0] * (Y[:, 0] - Y[:, 1])) / np.sum(D[:, 0] ** 2); perm = np.roll(np.arange(N), 1); sub = np.sum(D[:, 0] * (Y[:, 0] - Y[perm, 1])) / np.sum(D[:, 0] ** 2)
ok('G6 folds by row and by subject', [row, sub], [th0 * se ** 2 / (sa ** 2 + se ** 2), th0], .06)
X = rng.normal(size=2000000); V = rng.normal(size=X.size); U = rng.normal(size=X.size); th0 = 2; dm, dl = .1 * X, -.2 * X; ok('G6 exact perturbation', np.mean((V - dm) * (U - dl + th0 * dm)), -.04, .003)
xs = (1.1 - sqrt(1.21 - .2)) / .2; ok('G6 drill', xs, .4751, 1e-4)
# ---- G7
for d, s in ((100, 1), (200, 2), (300, 3), (500, 5), (5000, 7)):
    k = math.ceil(s / 2); Mg = math.comb(d, s) / (math.comb(s, k) * math.comb(d - k, s - k)); le('G7 packing d=%d s=%d' % (d, s), max(4 * log(2), s / 4 * log(math.e * d / s)), log(Mg))
Z = rng.normal(size=4000000)
for tau in (sqrt(2), 2., 3.): le('G7 zero coordinate', np.mean(np.maximum(np.abs(Z) - tau, 0) ** 2), exp(-tau * tau / 2))
for d, s in ((1000, 10), (50, 50), (400, 100)):
    tau = sqrt(2 * log(math.e * d / s)); worst = max(np.mean((np.sign(mu + Z[:400000]) * np.maximum(np.abs(mu + Z[:400000]) - tau, 0) - mu) ** 2) for mu in (0, .5, 1, 2, 3, 5, 9)); z0 = np.mean(np.maximum(np.abs(Z) - tau, 0) ** 2)
    le('G7 upper bound d=%d s=%d' % (d, s), s * worst + (d - s) * z0, 7 * s * log(math.e * d / s))
ok('G7 Fano drill', 1 - (2 + log(2)) / log(1000), .610, 1e-3); ok('G7 drill', [sqrt(2 * log(100 * math.e)), 10 * .01 * (4 * log(100 * math.e) + 2 + 1 / math.e)], [3.348, 2.479], 2e-3)
h = np.linspace(.001, .5, 500); le('G7 coins', h * np.log((1 + h) / (1 - h)), 3 * h * h)
# ---- G8
n, k, p, gam, sg = 60, 2, 60000, 1.0, 1.0; U_ = rng.normal(size=(n, k)); W = rng.normal(size=(n, p)) * sqrt(gam / p); A = W @ W.T; w = np.linalg.eigvalsh(A); th = np.array([.6, .8]); K = U_ @ U_.T + A; Ki = np.linalg.inv(K)
bias = U_.T @ Ki @ U_ @ th - th; R1 = bias @ bias + sg ** 2 * np.trace(U_.T @ Ki @ Ki @ U_); Kt = Ki @ A @ Ki; R2 = gam / p * ((U_ @ th) @ Kt @ (U_ @ th) + sg ** 2 * np.trace(Kt))
print('     tail eigenvalues', w.min(), w.max(), ' U^TU', np.linalg.eigvalsh(U_.T @ U_)); le('G8 benign bound', R1 + R2, (9 * gam ** 2 / n ** 2 + 2 * gam / p) + 6 * sg ** 2 * k / n + 4 * sg ** 2 * n / p)
n, d, s = 200, 400, 4; ok('G8 penalty', [2 * sqrt(2 * log(40000) / 800), 2 * sqrt(2 * log(8e5) / 400)], [.3255, .5214], 1e-3)
def lasso(X, Y, lam, it=6000):
    n = len(Y); L = np.linalg.eigvalsh(X @ X.T / n).max(); t = np.zeros(X.shape[1])
    for _ in range(it): g = t - X.T @ (X @ t - Y) / n / L; t = np.sign(g) * np.maximum(np.abs(g) - lam / L, 0)
    return t
X = rng.normal(size=(n, d)); X *= sqrt(n) / np.linalg.norm(X, axis=0); ts = np.zeros(d); ts[:s] = 1; lam = 2 * sqrt(2 * log(2 * d / .05) / n); Y = X @ ts + rng.normal(size=n); th = lasso(X, Y, lam); De = th - ts
le('G8 cone', np.abs(De[s:]).sum(), 3 * np.abs(De[:s]).sum()); le('G8 slow bound', np.sum((X @ De) ** 2) / n, 3 * lam * s)
X2 = np.column_stack([X[:, 0], X]); t2 = lasso(X2, Y, lam); ok('G8 duplicated column, same fit', np.max(np.abs(X2 @ t2 - X @ th)), 0, 1e-3)
ok('G8 effective ranks', [20 / 10, 10 / .01, 100 / (1000 * 1e-4)], [2, 1000, 1000])
# ---- G9
X = rng.normal(size=(3, 6)); y = rng.normal(size=3); P = np.diag([1, 2, 3, .5, 1, 4.]); w = w0 = rng.normal(size=6); eta = 3 / np.linalg.eigvalsh(X @ P @ X.T).max()
for _ in range(60000): w = w - eta * P @ X.T @ (X @ w - y) / 3
ok('G9 preconditioned limit', w, w0 + P @ X.T @ np.linalg.pinv(X @ P @ X.T) @ (y - X @ w0), 1e-6); Pi = np.diag([1., 3]); x = np.array([1., 1]); ok('G9 two tests', Pi @ x * 2 / (x @ Pi @ x), [.5, 1.5])
Wu = sum((2. ** -j) * rng.choice([-1, 1], 400000) for j in range(30)); ok('G9 uniform law', [np.mean(Wu < 1), np.var(Wu), np.max(np.abs(Wu)) <= 2], [.75, 4 / 3, 1], .01)
H = np.diag([2., 1]) + .3; C = np.array([[1., 1]]); c = np.array([.5]); b = np.array([3., 1]); Hi = np.linalg.inv(H)
sol = lambda b: Hi @ (b - C.T @ np.linalg.solve(C @ Hi @ C.T, C @ Hi @ b - c)); J = Hi - Hi @ C.T @ np.linalg.inv(C @ Hi @ C.T) @ C @ Hi; ok('G9 solution map', np.column_stack([(sol(b + e) - sol(b - e)) / 2e-5 for e in 1e-5 * np.eye(2)]), J, 1e-6)
ok('G9 drills', [.1 / (2 * 1.8), .1 / 4], [.02778, .025], 1e-5)
# ---- G10
def two(m, a, y, T=400, dt=.002, seed=1):
    r = np.random.default_rng(seed); u, w = r.normal(size=m), r.normal(size=m); K0 = (u @ u + w @ w) / m; f0 = m ** -a * (u @ w)
    for _ in range(int(20 / dt)): f = m ** -a * (u @ w); u, w = u - dt * m ** (a - 1) * w * (f - y), w - dt * m ** (a - 1) * u * (f - y)
    return K0, f0, (u @ u + w @ w) / m
for a, y in ((.5, 2.), (1., 2.)):
    K0, f0, K1 = two(4000, a, y); ok('G10 exact kernel a=%s' % a, K1, sqrt(K0 ** 2 + 4 * 4000 ** (2 * a - 2) * (y * y - f0 ** 2)), .02)
h = np.ones(2000000)
for _ in range(10): h = h * rng.chisquare(20, h.size) / 20
ok('G10 fourth moment', np.mean(h ** 2), 1.1 ** 10, .06); ok('G10 numbers', [(1 + 2 / 4096) ** 48, .03 / (math.e * .2), 1.02 ** 100], [1.0237, .05518, 7.2446], 1e-4)
import scipy.linalg as sl
Kb = np.diag([1., .2]); d = .01; Kt = Kb + d * np.array([[0, 1], [1, 0]]); r0 = np.array([1., 2]); worst = max(np.linalg.norm(sl.expm(-Kt * t) @ r0 - sl.expm(-Kb * t) @ r0) for t in np.linspace(0, 40, 200)); le('G10 uniform bound', worst, d / (math.e * (.2 - d)) * np.linalg.norm(r0))
# ---- G11
ok('G11 Bessel mean', [quad(lambda y: (np.exp(-(y - 1) ** 2 / (2 * T)) - np.exp(-(y + 1) ** 2 / (2 * T))) / sqrt(2 * pi * T), 0, 60) for T in (1, 4)], [2 * Phi(1) - 1, 2 * Phi(.5) - 1], 1e-6)
R = np.linalg.norm(np.array([1., 0, 0]) + rng.normal(size=(1000000, 3)), axis=1); ok('G11 Bessel mean, simulated', np.mean(1 / R), .6827, .004)
x0 = 2 * rng.normal(size=2000000); z = rng.normal(size=x0.size); ok('G11 regression constant', np.mean((-(x0 + z) / 5 + z) ** 2), .8, .004)
# ---- G12
ok('G12 uniform and exponential', quad(lambda u: (u + np.log1p(-np.minimum(u, 1 - 1e-12))) ** 2, 0, 1, 4000001), 5 / 6, 2e-4)
S1 = np.array([[2., .5], [.5, 1]]); S2 = np.array([[1., -.3], [-.3, 3]]); q = sl.sqrtm; r1 = q(S1); M = q(r1 @ S2 @ r1); A = np.linalg.inv(r1) @ M @ np.linalg.inv(r1); ok('G12 optimal map', A @ S1 @ A, S2, 1e-9)
XX = rng.multivariate_normal([0, 0], S1, 400000); ok('G12 cost', np.mean(np.sum((XX - XX @ A) ** 2, 1)), np.trace(S1 + S2 - 2 * M), .03)
B = q(np.array([[5., 4], [4, 5]])); ok('G12 problem', [B[0, 0], B[0, 1], 2 + 10 - 2 * np.trace(B)], [2, 1, 4], 1e-9); ok('G12 score that is fooled', 2 - 2 * sqrt(2 / pi), .4042, 1e-4)
v = 1 - exp(-2); ok('G12 drill', [2 / (2 * (math.e ** 2 - 1)), v - 1 - log(v)], [.1565, .0101], 1e-4); ok('G12 start time', [.5 * log(1 + 4 * 3072 / 4e-4), 2 * sqrt(60) / (2 * sqrt(exp(10) - 1)), sqrt(1e-6 * 60 + .12)], [8.62, .0522, .3465], 5e-3)
# ---- cumulative sets and examinations
ok('B1', sum(max(max(S[j] - S[i] for i in range(4) for j in range(i, 4)) for _ in [0]) for S in ([0, a, a + b_, a + b_ + c_] for a in (1, -1) for b_ in (1, -1) for c_ in (1, -1))), 11)
E = lambda f: quad(lambda x: f(x) * np.exp(-x), 0, 80, 800001); ok('C1', [E(lambda x: x * x - 4 * x + 2), E(lambda x: (x * x - 4 * x + 2) ** 2)], [0, 4], 1e-4)
l = log(math.e * 1e4 / 20); ok('D1', [l, sqrt(2 * l / 500), .002 * 20 * (4 * l + 2 + 1 / math.e), .002 * 20 * l / 128], [7.215, .1699, 1.249, .002255], 1e-3)
X = np.array([[1., 0, 1], [0, 1, 1]]); y = np.array([1., 2]); P = np.diag([1, 1, 4.]); ok('E1', np.concatenate([X.T @ np.linalg.solve(X @ X.T, y), P @ X.T @ np.linalg.solve(X @ P @ X.T, y)]), [0, 1, 1, -1 / 3, 2 / 3, 4 / 3])
be, et, la = .9, .05, 1.; w1 = np.zeros(20000); w0 = np.zeros(20000)
for _ in range(3000): w1, w0 = (1 + be - et * la) * w1 - be * w0 - et * rng.normal(size=w1.size), w1
ok('E5', w1.var(), (1 + be) * et / ((1 - be) * la * (2 * (1 + be) - et * la)), .012)
v = 1 + 3 * exp(-2); ok('G1', [.5 * (v - 1 - log(v)), sqrt(v) - 1, 1 / (2 * (math.e ** 2 - 1)), .5 * (3 - log(4)) * exp(-2)], [.0326, .1857, .0783, .1092], 1e-4)
v0, c, T = 4., 1.5, 2.; vT = 1 + 3 * exp(-2 * T); z = vT; N = 200000; h = T / N
for i in range(N): z *= exp(2 * h * (1 - c / (1 + 3 * exp(-2 * (T - (i + .5) * h)))))
ok('G5', z, vT * exp(-2 * (c - 1) * T) * (v0 / vT) ** c, 1e-6)
u = np.linspace(1e-6, .2, 50); H2 = [quad(lambda x: (np.sqrt(np.where((x > 0) & (x < 1), 2 * np.clip(x, 0, 1), 0)) - np.sqrt(np.where((x > e) & (x < 1 + e), 2 * np.clip(x - e, 0, 1), 0))) ** 2, -.1, 1.4, 300001) for e in u]; le('Exam I.3 distance from below', 2 * u - 1e-4, H2); le('Exam I.3 distance from above', H2, 4 * u + 1e-4)
ok('Exam II.4', [sqrt(2 - 2 * sqrt(2 / pi)) / (2 * sqrt(exp(8) - 1)), sqrt(.0201)], [.0058, .1418], 1e-4)
print('ALL OK' if not bad else '%d FAILED' % bad); sys.exit(bool(bad))
