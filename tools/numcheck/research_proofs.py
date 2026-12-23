"""Numerical tests of the proofs added to the research modules (course/proofs/fr-*.txt)."""
import numpy as np
from math import *
from scipy.optimize import minimize, linprog
rng = np.random.default_rng(3); n_ok = 0


def ok(name, cond):
    global n_ok
    assert cond, name; n_ok += 1


# 73.1: a law with infinite fourth moment (for 2.5 degrees of freedom the distance also shrinks, 0.12, 0.068, 0.042 at n = 400, 1600, 6400)
n, d = 1500, 750; X = rng.standard_t(3.5, size=(n, d)) / sqrt(3.5 / 1.5); ev = np.linalg.eigvalsh(X.T @ X / n); g = .5; b = (1 + sqrt(g))**2; a = (1 - sqrt(g))**2
xs = np.linspace(a, b, 40001); den = np.sqrt((b - xs) * (xs - a)) / (2 * pi * g * xs)
for q in (.5, 1., 1.5): ok('marchenko pastur, heavy tails %.3f' % q, abs((ev <= q).mean() - den[xs <= q].sum() * (xs[1] - xs[0])) < .015)
A = rng.normal(size=(30, 20)); B = A + .3 * rng.normal(size=(30, 20)); ok('mirsky', ((np.linalg.svd(A)[1] - np.linalg.svd(B)[1])**2).sum() <= ((A - B)**2).sum())
# 73.5: covariances of the two processes, the finite Gordon inequality, and the comparison for a small problem
for _ in range(50):
    w, w2, u, u2 = rng.normal(size=3), rng.normal(size=3), rng.normal(size=4), rng.normal(size=4); N = np.linalg.norm
    cx = (w @ w2) * (u @ u2) + N(w) * N(w2) * N(u) * N(u2); cy = N(w) * N(w2) * (u @ u2) + N(u) * N(u2) * (w @ w2); ok('covariances', abs(cx - cy - (N(w) * N(w2) - w @ w2) * (N(u) * N(u2) - u @ u2)) < 1e-9 and cx - cy >= -1e-9)
R = 40000; W = rng.normal(size=(12, 3)); U = rng.normal(size=(9, 4)); psi = rng.normal(size=(12, 9)); nw, nu_ = np.linalg.norm(W, axis=1), np.linalg.norm(U, axis=1)
G = rng.normal(size=(R, 4, 3)); eta = rng.normal(size=R); gg, hh = rng.normal(size=(R, 4)), rng.normal(size=(R, 3))
UG = np.einsum('ua,rab,wb->rwu', U, G, W); Phi = (UG + psi).max(2).min(1); MX = (UG + np.outer(nw, nu_) * eta[:, None, None] + psi).max(2).min(1); ph = (nw[None, :, None] * (gg @ U.T)[:, None, :] + nu_[None, None, :] * (hh @ W.T)[:, :, None] + psi).max(2).min(1)
for c in np.quantile(ph, [.02, .1, .3, .6]): ok('gordon', (MX < c).mean() <= (ph < c).mean() + .01); ok('cgmt', (Phi < c).mean() <= 2 * (ph <= c).mean() + .01)
# convex case: min over the ball in w, max over the ball in u of u'Gw + p'w + |w|^2/2 - |u|^2/2 (values by the saddle point equations where interior)
def val(G, p): # interior saddle: u = Gw, minimize |Gw|^2/2 + p'w + |w|^2/2
    w = -np.linalg.solve(G.T @ G + np.eye(3), p); return .5 * p @ w
def aux(g, h, p): # max over u with norm s: |w| s |g| + s h'w - s^2/2, s >= 0, minimize over w
    f = lambda w: .5 * max(0, np.linalg.norm(w) * np.linalg.norm(g) + h @ w)**2 + p @ w + .5 * w @ w
    return min(minimize(f, x0, method='BFGS').fun for x0 in (-p / 4, -p, rng.normal(size=3)))
p = np.array([1., .5, -.3]); V1 = np.array([val(rng.normal(size=(6, 3)), p) for _ in range(3000)]); V2 = np.array([aux(rng.normal(size=6), rng.normal(size=3), p) for _ in range(1200)])
for c in np.quantile(V2, [.1, .3, .7, .9]): ok('cgmt lower', (V1 < c).mean() <= 2 * (V2 <= c).mean() + .05); ok('cgmt upper', (V1 > c).mean() <= 2 * (V2 >= c).mean() + .05)
# 77.2: the bound on the change of the score, one-dimensional mixture, and its exact form
mu, wt, v0 = np.array([-2., 1.5]), np.array([.4, .6]), .5
def score(x, t):
    m = mu * exp(-t); v = v0 * exp(-2 * t) + 1 - exp(-2 * t); p = wt * np.exp(-(x[:, None] - m)**2 / (2 * v)); return (p * (m - x[:, None])).sum(1) / v / p.sum(1)
n = 1000000; X0 = mu[(rng.random(n) > .4).astype(int)] + sqrt(v0) * rng.normal(size=n); ts = [0., .1, .3, .6, 1., 2.]; path = [X0]
for s, t in zip(ts, ts[1:]): path.append(exp(-(t - s)) * path[-1] + sqrt(1 - exp(-2 * (t - s))) * rng.normal(size=n))
S = [score(x, t) for x, t in zip(path, ts)]; I = [(s * s).mean() for s in S]; Lip = max(np.abs(np.gradient(score(np.linspace(-6, 6, 4001), t), 12 / 4000)).max() for t in ts)
for i in range(5):
    r = ts[i + 1] - ts[i]; ok('increment', abs(((S[i] - S[i + 1])**2).mean() - (I[i] - I[i + 1] + 2 * (1 - exp(-r)) * I[i + 1])) < .02); ok('monotone', I[i + 1] <= exp(2 * r) * I[i] + .01)
ok('I <= dL', max(I) <= Lip); ok('constants', all(exp(2 * h) - 1 <= 7 * h for h in np.linspace(.001, 1, 200)))
# 79.3: the minimizer for linear attention
Lam = np.diag([2., 1., .5]); N_ = 6; Xs = rng.normal(size=(400000, N_, 3)) * np.sqrt(np.diag(Lam)); Sh = np.einsum('rna,rnb->rab', Xs, Xs) / N_; M2 = np.einsum('rab,rbc->ac', Sh, Sh) / len(Sh); Gam = (1 + 1 / N_) * Lam + np.trace(Lam) / N_ * np.eye(3)
ok('second moment', np.abs(M2 - Lam @ Gam).max() < .03 * np.abs(Lam @ Gam).max()); ok('minimizer', np.abs(Sh.mean(0) @ np.linalg.inv(M2) - np.linalg.inv(Gam)).max() < .01)
# 80.5: missing mass
P = rng.dirichlet(np.ones(300) * .3); n = 200; EM = (P * (1 - P)**n).sum(); EN = (n * P * (1 - P)**(n - 1)).sum() / n; ok('good turing', 0 <= EN - EM <= 1 / n)
cnt = rng.multinomial(n, P, size=20000); ok('singletons', abs((cnt == 1).sum(1).mean() / n - EN) < .003); ok('missing', abs(((cnt == 0) * P).sum(1).mean() - EM) < .003)
# 81.3: composite null on a finite set, the numeraire from the concave program, with an atom that every null law misses
for trial in range(6):
    m = 7; Pn = rng.dirichlet(np.ones(m), size=4); Q = rng.dirichlet(np.ones(m))
    if trial % 2: Pn[:, 0] = 0; Pn /= Pn.sum(1, keepdims=True)
    idx = np.arange(m) if not trial % 2 else np.arange(1, m); q, Pp = Q[idx], Pn[:, idx]
    r = minimize(lambda e: -(q * np.log(e)).sum(), np.ones(len(idx)) * .9, jac=lambda e: -q / e, bounds=[(1e-9, None)] * len(idx), constraints=[{'type': 'ineq', 'fun': lambda e: 1 - Pp @ e, 'jac': lambda e: -Pp}], method='SLSQP', options={'ftol': 1e-14, 'maxiter': 1000}); E = r.x
    best = -linprog(-q / E, A_ub=Pp, b_ub=np.ones(4), bounds=[(0, None)] * len(idx)).fun; ok('numeraire %.6f' % best, best <= q.sum() + 1e-4)
# 83.4: omniprediction, exact enumeration on random finite problems
for _ in range(300):
    nx = 12; px = rng.dirichlet(np.ones(nx)); f = rng.random(nx); lev = rng.integers(0, 3, nx); vals = np.array([(px[lev == v] @ f[lev == v]) / px[lev == v].sum() if (lev == v).any() else .5 for v in range(3)]); vals = np.clip(vals + .03 * rng.normal(size=3), 0, 1)
    if len(set(vals)) < 3: continue
    C = [np.ones(nx)] + [rng.random(nx) for _ in range(5)]; al = max(abs((px * c * (f - vals[v]) * (lev == v)).sum()) for c in C for v in range(3))
    t0, t1, s0, s1 = rng.random(), rng.random(), rng.random(), rng.random(); L = lambda a, y: (s1 * np.abs(a - t1) + .5 * (a - 1)**2) if y else (s0 * np.abs(a - t0) + .5 * a**2); lip = max(s0, s1) + 1; gr = np.linspace(0, 1, 2001); BB = np.abs(L(gr, 1) - L(gr, 0)).max()
    k = np.array([gr[np.argmin((1 - v) * L(gr, 0) + v * L(gr, 1))] for v in vals]); risk = lambda a: (px * ((1 - f) * L(a, 0) + f * L(a, 1))).sum(); ok('omniprediction', all(risk(k[lev]) <= risk(c) + (4 * lip + 2 * BB) * 3 * al + 1e-3 for c in C))
print('research proofs: %d checks, ALL OK' % n_ok)
