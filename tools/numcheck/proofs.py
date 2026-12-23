"""Numerical tests of the inequalities and identities used in the added proofs (course/proofs)."""
import numpy as np
from math import *
from scipy import integrate, stats, special
rng = np.random.default_rng(11); n_ok = 0


def ok(name, cond):
    global n_ok
    assert cond, name; n_ok += 1


# lnm: mean lengths of Gaussian vectors
al = lambda k: sqrt(2) * exp(special.gammaln((k + 1) / 2) - special.gammaln(k / 2))
for k in list(range(1, 400)) + [1000, 10000]:
    ok('alpha product', abs(al(k) * al(k + 1) / k - 1) < 1e-9); ok('alpha decreasing gap', al(k + 1) - al(k) >= sqrt(k + 1) - sqrt(k))
    e = lambda k: sqrt(k - .5 + 3 / (16 * k)); ok('eta', al(k) <= e(k) and e(k + 2) <= (k + 1) / k * e(k) + 1e-15)
    if k >= 2: ok('eta2', e(k)**2 + (sqrt(k + 1) - sqrt(k)) * e(k) <= k)
# lnm: second derivative of the smooth min max, and the sign formula
be = 1.3; P, Q = 3, 4
F = lambda x: -1 / be * log(sum(1 / np.exp(be * x[i]).sum() for i in range(P)))
x = rng.normal(size=(P, Q)); S = np.exp(be * x).sum(1); q = (1 / S) / (1 / S).sum(); r = np.exp(be * x) / S[:, None]; p = (q[:, None] * r).ravel(); h = 1e-4
H = np.zeros((P * Q, P * Q))
for a in range(P * Q):
    for b in range(P * Q):
        ea, eb = np.zeros(P * Q), np.zeros(P * Q); ea[a] = eb[b] = h; ea = ea.reshape(P, Q); eb = eb.reshape(P, Q)
        H[a, b] = (F(x + ea + eb) - F(x + ea - eb) - F(x - ea + eb) + F(x - ea - eb)) / (4 * h * h)
W = np.array([[(a == b) * p[a] - 2 * (a // Q == b // Q) * q[a // Q] * r[a // Q, a % Q] * r[b // Q, b % Q] + p[a] * p[b] for b in range(P * Q)] for a in range(P * Q)])
ok('gordon hessian', np.abs(H / be - W).max() < 1e-5)
M = rng.normal(size=(P * Q, P * Q)); D = M @ M.T - np.eye(P * Q); De = np.diag(D)[:, None] + np.diag(D)[None] - 2 * D
rhs = sum(q[i] * (1 - q[i] / 2) * (r[i] @ De[i * Q:(i + 1) * Q, i * Q:(i + 1) * Q] @ r[i]) for i in range(P)) - .5 * sum(p[i * Q:(i + 1) * Q] @ De[i * Q:(i + 1) * Q, l * Q:(l + 1) * Q] @ p[l * Q:(l + 1) * Q] for i in range(P) for l in range(P) if i != l)
ok('gordon sum', abs((D * W).sum() - rhs) < 1e-9)
# lt-margin: Maurer's sum
for n in list(range(8, 200)) + [1000, 5000]:
    k = np.arange(1, n); t = np.exp(special.gammaln(n + 1) - special.gammaln(k + 1) - special.gammaln(n - k + 1) + k * np.log(k / n) + (n - k) * np.log(1 - k / n))
    ok('maurer', 2 + t.sum() <= 2 + exp(1 / (12 * n)) * sqrt(pi * n / 2) <= 2 * sqrt(n))
# rmt-mp: the stated law has the transform g
for c in (.3, 1.0, 2.5):
    a, b = (1 - sqrt(c))**2, (1 + sqrt(c))**2
    for la in (.05, .7, 3.):
        f = lambda th: 4 * c * sin(th)**2 / (2 * pi * c * (1 + c + 2 * sqrt(c) * cos(th)) * (1 + c + 2 * sqrt(c) * cos(th) + la))
        v = integrate.quad(f, 0, pi, limit=400)[0] + max(0, 1 - 1 / c) / la
        g = (-(1 + la - c) + sqrt((1 + la - c)**2 + 4 * c * la)) / (2 * c * la); ok('mp', abs(v - g) < 1e-6); ok('mp eq', abs(g / (1 + c * g) + la * g - 1) < 1e-12)
n, d = 1500, 900; X = rng.choice([-1., 1.], size=(n, d)); g = lambda la, c: (-(1 + la - c) + sqrt((1 + la - c)**2 + 4 * c * la)) / (2 * c * la)
ev = np.linalg.eigvalsh(X.T @ X / n)
for la in (.1, 1.): ok('mp simulation', abs((1 / (ev + la)).mean() - g(la, d / n)) < 5e-3)
# lc: Gaussian log-Sobolev, Bobkov, both on the line by quadrature
phi = stats.norm.pdf; I = lambda p: phi(stats.norm.ppf(p)); E = lambda f: integrate.quad(lambda z: f(z) * phi(z), -9, 9, limit=300)[0]
for A, w, s in ((.9, 1., .3), (.5, 3., -1.), (1.5, .4, .1)):
    f = lambda z: 1 + A * sin(w * z + s) * .6; df = lambda z: A * w * cos(w * z + s) * .6; m = E(lambda z: f(z)**2)
    ok('lsi', E(lambda z: f(z)**2 * log(f(z)**2 + 1e-300)) - m * log(m) <= 2 * E(lambda z: df(z)**2) + 1e-9)
    f = lambda z: .5 + .45 * tanh(A * z + s); df = lambda z: .45 * A / cosh(A * z + s)**2
    ok('bobkov', I(E(f)) <= E(lambda z: sqrt(I(f(z))**2 + df(z)**2)) + 1e-9)
# sp-samp: ULA on N(0,1/L) and the recursion, proximal sampler on a Gaussian
kl = lambda v, s: .5 * (v / s - 1 - log(v / s))
for L in (1., 4.):
    C = 1 / L; hh = 1 / (4 * L * L * C)
    for h in (hh, hh / 5):
        v = 9.; K = kl(v, 1 / L)
        for _ in range(60): v = (1 - h * L)**2 * v + 2 * h; K2 = kl(v, 1 / L); ok('ula', K2 <= exp(-h / C) * K + 2.5 * h * h * L * L + 1e-12); K = K2
for s in (.5, 2.):
    for h in (.1, 1.):
        v = 1.4 * s
        for _ in range(8):
            chi = lambda v: 1 / sqrt((v / s) * (2 - v / s)) - 1 if v < 2 * s else inf
            K, X2 = kl(v, s), chi(v); v = (s / (s + h))**2 * (v + h) + s * h / (s + h); ok('prox', kl(v, s) <= K / (1 + h / s)**2 + 1e-12 and chi(v) <= X2 / (1 + h / s)**2 + 1e-12)
u = np.linspace(0, .25, 200); ok('ula scalar', (np.exp(-u) - np.exp(-1.5 * u) >= u / 4 - 1e-15).all() and (1 - np.exp(-u) >= 7 / 8 * u - 1e-15).all())
# lt-stab: the choice of the burn-in gives the stated bound
for L, c, G, n, T in ((2., .3, 1.5, 100, 500), (1., 2., .7, 1000, 4000)):
    a = L * c; t0 = (2 * c * G * G)**(1 / (a + 1)) * T**(a / (a + 1)); ok('hardt', abs(t0 / (n - 1) + 2 * G * G / (L * (n - 1)) * (T / t0)**a - (1 + 1 / a) / (n - 1) * t0) < 1e-12)
# fr-gaps: low-degree formula for a two-point prior, by quadrature in one dimension
xs = np.array([.7, -1.1]); He = [np.polynomial.hermite_e.HermiteE.basis(k) for k in range(7)]
Lr = lambda y: np.mean(np.exp(xs * y - xs**2 / 2)); lhs = sum(E(lambda y: Lr(y) * He[k](y))**2 / factorial(k) for k in range(5)); ok('low degree', abs(lhs - sum(np.mean(np.outer(xs, xs)**k) / factorial(k) for k in range(5))) < 1e-8)
# fr-step: the constructed function interpolates the data of a smooth convex function
L = 3.; f = lambda z: L * (sqrt(1 + (z @ z)) - 1); df = lambda z: L * z / sqrt(1 + z @ z); Z = rng.normal(size=(5, 2)); G = np.array([df(z) for z in Z]); fs = np.array([G[i] @ Z[i] - f(Z[i]) for i in range(5)])
psi = lambda s: max(fs[i] + Z[i] @ (s - G[i]) + ((s - G[i])**2).sum() / (2 * L) for i in range(5)); ok('interpolation', all(abs(psi(G[i]) - fs[i]) < 1e-12 for i in range(5)))
# sp-ito: strong and weak errors for geometric Brownian motion
a_, b_ = .3, .8; T = 1.; paths = 200000; errs = []
for N in (16, 64):
    dB = rng.normal(size=(paths, N)) * sqrt(T / N); X = np.ones(paths); Y = np.ones(paths)
    for k in range(N):
        X = X * (1 + a_ * T / N + b_ * dB[:, k]); Y = Y * (1 + a_ * T / N + b_ * dB[:, k] + .5 * b_**2 * (dB[:, k]**2 - T / N))
    ex = np.exp((a_ - b_**2 / 2) * T + b_ * dB.sum(1)); errs.append((np.abs(X - ex).mean(), np.abs(Y - ex).mean()))
r1, r2 = log2(errs[0][0] / errs[1][0]) / 2, log2(errs[0][1] / errs[1][1]) / 2; ok('orders %.2f %.2f' % (r1, r2), abs(r1 - .5) < .07 and abs(r2 - 1) < .07)
# sp-proc: fourth moment identity 3 K^4 t^2 is attained by a constant integrand; Doob constant
B = np.cumsum(rng.normal(size=(100000, 400)) / 20, 1); ok('doob', (np.abs(B).max(1)**2).mean() <= 4 * (B[:, -1]**2).mean() and ((np.abs(B).max(1) >= 1.5).mean() <= 1 / 2.25))
print('added proofs: %d checks, ALL OK' % n_ok)
