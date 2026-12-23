"""Module L7: angles, Davis-Kahan, majorization, Horn, Jensen, Lidskii, and every number of the new examples and problems."""
import numpy as np
from math import *
rng = np.random.default_rng(7); n_ok = 0; S = lambda n: (lambda a: a + a.T)(rng.normal(size=(n, n))); ev = lambda A: np.sort(np.linalg.eigvalsh(A))[::-1]


def ok(name, cond):
    global n_ok
    assert cond, name; n_ok += 1


def maj(x, y, t=1e-9):
    a, b = np.cumsum(np.sort(x)[::-1]), np.cumsum(np.sort(y)[::-1]); return (a <= b + t).all() and abs(a[-1] - b[-1]) < t


for _ in range(200):
    n = rng.integers(3, 8); k = rng.integers(1, n); k = min(k, n - 1)
    V = np.linalg.qr(rng.normal(size=(n, n)))[0]; H = np.linalg.qr(rng.normal(size=(n, n)))[0]; V, Hk, Hp = V[:, :k], H[:, :k], H[:, k:]; c = np.linalg.svd(Hk.T @ V)[1]; si = np.sqrt(np.maximum(0, 1 - c**2)); P, Q = V @ V.T, Hk @ Hk.T
    ok('sines', abs(np.linalg.norm(Hp.T @ V) - np.linalg.norm(si)) < 1e-7); ok('projections', abs(np.linalg.norm(P - Q) - sqrt(2) * np.linalg.norm(si)) < 1e-7); ok('largest sine', abs(np.linalg.norm(P - Q, 2) - si.max()) < 1e-6)
    A, E = S(n), .1 * S(n); w, U = np.linalg.eigh(-A); w2, U2 = np.linalg.eigh(-(A + E)); d = -w[k - 1] + w2[k]
    if d > 0: ok('davis kahan', np.linalg.norm(U2[:, k:].T @ U[:, :k]) <= np.linalg.norm(E @ U[:, :k]) / d + 1e-9)
    ok('schur', maj(np.diag(A), ev(A))); D = ev(A + E * 10) - ev(A); ok('lidskii', maj(D, ev(E * 10))); ok('hoffman wielandt', (D**2).sum() <= np.linalg.norm(E * 10)**2 + 1e-9); ok('abs', abs(D).sum() <= abs(ev(E * 10)).sum() + 1e-9)
    y = rng.normal(size=n); Ds = np.zeros((n, n))
    for w_ in rng.dirichlet(np.ones(4)): Ds += w_ * np.eye(n)[rng.permutation(n)]
    x = Ds @ y; ok('averages', maj(x, y)); ok('convex', (x**2).sum() <= (y**2).sum() + 1e-9 and np.exp(x).sum() <= np.exp(y).sum() + 1e-9)
    # the algorithm of the averaging theorem and of Horn's theorem
    xs, z = np.sort(x)[::-1], np.sort(y)[::-1].copy(); M = np.diag(z).astype(float); steps = 0
    while np.abs(xs - z).max() > 1e-10:
        j = next(i for i in range(n) if xs[i] > z[i] + 1e-11); i = max(l for l in range(j) if xs[l] < z[l] - 1e-11); dl = min(z[i] - xs[i], xs[j] - z[j]); t = dl / (z[i] - z[j]); a, b_, d_ = M[i, i], M[i, j], M[j, j]
        lo, hi, tg = 0., pi / 2, (1 - t) * a + t * d_; f = lambda p: cos(p)**2 * a + sin(p)**2 * d_ - 2 * cos(p) * sin(p) * b_ - tg
        for _k in range(80):
            m_ = (lo + hi) / 2
            if (f(lo) > 0) == (f(m_) > 0): lo = m_
            else: hi = m_
        R = np.eye(n); R[i, i] = R[j, j] = cos(lo); R[i, j] = -sin(lo); R[j, i] = sin(lo); M = R @ M @ R.T; z[i] -= dl; z[j] += dl; steps += 1; assert steps < 2 * n
    ok('horn diagonal', np.abs(np.diag(M) - xs).max() < 1e-7); ok('horn spectrum', np.abs(ev(M) - np.sort(y)[::-1]).max() < 1e-7)
# numbers on the page
th = np.radians; V = np.eye(4)[:, :2]; Wm = np.array([[sqrt(3), 1, 1, sqrt(3)], [sqrt(3), -1, 1, -sqrt(3)]]).T / (2 * sqrt(2)); ok('orthonormal', np.allclose(Wm.T @ Wm, np.eye(2))); ok('L7.1', np.allclose(np.linalg.svd(Wm.T @ V)[1], [cos(pi / 6), .5]) and abs(degrees(acos(Wm[0, 0])) - 52.2) < .1)
ang = lambda dl: degrees(.5 * atan2(2 * .01, dl)); ok('question', abs(ang(.01) - 31.7) < .05); ok('retrieval', abs(2 * sqrt(2) * .5 / 6.9 - .205) < 5e-4)
T1 = np.array([[2, 1, 0], [1, 2, 0], [0, 0, 3]]) / 3; T2 = np.array([[3, 0, 1], [0, 4, 0], [1, 0, 3]]) / 4; D = T2 @ T1; ok('L7.3', np.allclose(D @ [6, 0, 0], [3, 2, 1]) and np.allclose(D, [[1 / 2, 1 / 4, 1 / 4], [1 / 3, 2 / 3, 0], [1 / 6, 1 / 12, 3 / 4]]) and np.allclose(D.sum(0), 1))
A = np.diag([4., 2, 0]); E = np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0.]]); ok('L7.4', np.allclose(ev(A + E) - ev(A), [sqrt(2) - 1, 1 - sqrt(2), 0]) and np.allclose(ev(E), [1, 0, -1]))
print('module L7: %d checks, ALL OK' % n_ok)
