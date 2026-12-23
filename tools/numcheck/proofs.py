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
# rmt-mp: one spike, the scalar equation and a simulation above and below the threshold
for c, l in ((.25, 1.), (1.5, 2.)):
    t = 1 / (1 + l); lam = 1 / t + c / (1 - t); ok('bbp value', abs(lam - (1 + l) * (1 + c / l)) < 1e-12)
    ok('bbp t', abs((lam + 1 - c - sqrt((lam - 1 - c)**2 - 4 * c)) / (2 * lam) - t) < 1e-12)
    dl = -1 / t**2 + c / (1 - t)**2; ok('bbp vector', abs(-dl / (lam * (1 + l)) - (1 - c / l**2) / (1 + c / l)) < 1e-12)
    m = integrate.quad(lambda th: 4 * c * sin(th)**2 / (2 * pi * c * (1 + c + 2 * sqrt(c) * cos(th)) * (lam - 1 - c - 2 * sqrt(c) * cos(th))), 0, pi)[0] + max(0, 1 - 1 / c) / lam
    ok('bbp companion', abs(c * m + (1 - c) / lam - t) < 1e-8)
for l, want, wu in ((1., 2.5, .6), (.3, 2.25, 0.)):
    X = rng.normal(size=(6000, 1500)); X[:, 0] *= sqrt(1 + l); w, V = np.linalg.eigh(X.T @ X / 6000); ok('bbp simulation %.3f %.3f' % (w[-1], V[0, -1]**2), abs(w[-1] - want) < .08 and abs(V[0, -1]**2 - wu) < .06)
# sp-erg: Cheeger for random reversible lazy chains on five states
for _ in range(100):
    Wt = rng.random((5, 5))**6; Wt = Wt + Wt.T; dg = Wt.sum(1); Pm = .5 * np.eye(5) + .5 * Wt / dg[:, None]; pi_ = dg / dg.sum(); Qm = pi_[:, None] * Pm
    gap = 1 - np.sort(np.linalg.eigvals(Pm).real)[-2]; cond = min(Qm[np.ix_(S, [j for j in range(5) if j not in S])].sum() / pi_[S].sum() for b in range(1, 31) for S in [[j for j in range(5) if b >> j & 1]] if pi_[S].sum() <= .5)
    ok('cheeger', cond**2 / 2 <= gap + 1e-12 and gap <= 2 * cond + 1e-12)
# dl-linear: direction and length of gradient descent on separable data
# (the error in the slope decays like k**-e, e = least eigenvalue of sum alpha_i z_i z_i^T, so the support vectors are chosen nearly orthogonal)
Zd = np.array([[1., .2], [-.1, 1.5], [2., 1.]]); w = np.zeros(2); ks = {}
for k in range(1, 400001):
    w = w + .5 * (Zd / (1 + np.exp(Zd @ w))[:, None]).sum(0)
    if k in (4000, 400000): ks[k] = w.copy()
from scipy.optimize import minimize
hw = minimize(lambda v: v @ v, [1, 1], constraints=[{'type': 'ineq', 'fun': lambda v: Zd @ v - 1}]).x
ok('max margin', np.linalg.norm((ks[400000] - ks[4000]) / log(100) - hw) < .02 and np.linalg.norm(ks[400000] / np.linalg.norm(ks[400000]) - hw / np.linalg.norm(hw)) < .05)
# dl-linear: a data set with a support vector that has coefficient 0, where the remainder grows like log log k
w1 = w2 = 0.; rec = {}
for k in range(1, 2000001):
    a1 = 1 / (1 + exp(w1)); a2 = 1 / (1 + exp(w1 + w2)); w1 += .5 * (a1 + a2); w2 += .5 * a2                      # z_1 = (1,0), z_2 = (1,1), limit direction (1,0), v = (0,1)
    if k in (2000, 2000000): rec[k] = (w1, w2)
ok('degenerate slope', abs((rec[2000000][0] - rec[2000][0]) / log(1000) - 1) < .02)
ok('degenerate log log', abs((rec[2000000][1] - rec[2000][1]) / (log(log(2e6)) - log(log(2000))) - 1) < .15)
# dl-linear: deep linear networks, the claims of the proof
def prod(Ws):
    P = Ws[0]
    for A in Ws[1:]: P = A @ P
    return P
for trial in range(20):
    m_, d_ = 3, 4; wid = [(2,), (4,), (2, 3), (3, 2), (5, 2, 4)][trial % 5]; dims = [d_, *wid, m_]; Mm = rng.normal(size=(m_, d_)); Um, sm, Vm = np.linalg.svd(Mm, full_matrices=False); pp = min(dims[1:])
    best = .5 * (sm[pp:]**2).sum()
    # step 1: the perturbation with kernel vectors keeps the product, and the top coefficient is as stated
    Ws = [rng.normal(size=(dims[i + 1], dims[i])) for i in range(len(dims) - 1)]; r_ = 1; Ws[-1] = rng.normal(size=(m_, r_)) @ rng.normal(size=(r_, dims[-2]))
    N_ = len(Ws); Cs = [None] * (N_ + 1); Cs[N_] = np.eye(m_)
    for i in range(N_ - 1, -1, -1): Cs[i] = Cs[i + 1] @ Ws[i]
    i0 = next(i for i in range(1, N_ + 1) if np.linalg.matrix_rank(Cs[i], tol=1e-9) == dims[i]); kv = [rng.normal(size=d_)] + [np.linalg.svd(Cs[j])[2][-1] for j in range(1, i0)]
    ok('kernel index', i0 == N_)
    W2 = [A + .3 * np.outer(kv[j + 1], kv[j]) if j + 1 < i0 else A for j, A in enumerate(Ws)]; ok('product kept', np.allclose(prod(W2), prod(Ws)))
    lead = prod([np.outer(kv[j + 1], kv[j]) for j in range(i0 - 1)]) if i0 > 1 else np.eye(d_); want = np.outer(kv[i0 - 1], kv[0]) * np.prod([kv[j] @ kv[j] for j in range(1, i0 - 1)]); ok('leading coefficient', np.allclose(lead, want))
    # step 2: the path through a critical point of rank p with the wrong singular vectors
    if pp < m_:
        Ii = [0, 2][:pp]; Uu = Um[:, Ii]; Vv = np.diag(sm[Ii]) @ Vm[Ii]; Ee = Uu @ Vv - Mm; ok('critical', np.allclose(Uu.T @ Ee, 0) and np.allclose(Ee @ Vv.T, 0))
        for t_ in (.1, .5):
            Rt = np.eye(m_); e_i, e_j = Um[:, 2], Um[:, 1]; Rt = Rt + (cos(t_) - 1) * (np.outer(e_i, e_i) + np.outer(e_j, e_j)) + sin(t_) * (np.outer(e_j, e_i) - np.outer(e_i, e_j))
            Lt = .5 * np.linalg.norm(Rt @ Uu @ np.linalg.pinv(Uu) @ Rt.T @ Mm - Mm)**2; ok('path loss', abs(Lt - (.5 * np.linalg.norm(Ee)**2 - .5 * (sm[1]**2 - sm[2]**2) * sin(t_)**2)) < 1e-10)
    # gradient descent from a random start reaches the global value
    Ws = [rng.normal(size=(dims[i + 1], dims[i])) * .5 for i in range(N_)]
    def f_(x):
        A = []; o = 0
        for i in range(N_): n_ = dims[i + 1] * dims[i]; A.append(x[o:o + n_].reshape(dims[i + 1], dims[i])); o += n_
        E_ = prod(A) - Mm; g_ = []
        for i in range(N_):
            C_ = np.eye(m_)
            for B_ in reversed(A[i + 1:]): C_ = C_ @ B_
            g_.append((C_.T @ E_ @ (prod(A[:i]).T if i else np.eye(d_))).ravel())
        return .5 * (E_**2).sum(), np.concatenate(g_)
    res = minimize(f_, np.concatenate([A.ravel() for A in Ws]), jac=True, method='L-BFGS-B', options={'maxiter': 20000, 'ftol': 1e-15, 'gtol': 1e-10}); ok('global value %s %.6f %.6f' % (wid, res.fun, best), abs(res.fun - best) < 1e-6)
# lc: the quantity in the proof of the transport inequality does not increase (Gaussian measure, C = 1), and finite duality through the function f
gx = np.linspace(-7, 7, 2801); gw = np.exp(-gx**2 / 2); gw /= gw.sum()
for _ in range(5):
    cf = rng.normal(size=4); ff = cf[0] * np.sin(gx) + cf[1] * np.cos(2 * gx) + cf[2] * np.abs(np.sin(gx * 1.3)) + cf[3] * np.tanh(3 * gx); last = gw @ ff
    for t_ in (.05, .1, .2, .4, .6, .8, 1.):
        Qf = np.min(ff[None, :] + (gx[:, None] - gx[None, :])**2 / (2 * t_), axis=1); val = log(gw @ np.exp(t_ * Qf)) / t_; ok('transport quantity', val <= last + 1e-6); last = val
from scipy.optimize import linprog
for _ in range(5):
    xs, ys = rng.normal(size=(5, 2)), rng.normal(size=(6, 2)); nu_, pi2 = rng.dirichlet(np.ones(5)), rng.dirichlet(np.ones(6)); cc = .5 * ((xs[:, None] - ys[None])**2).sum(-1)
    Aeq = np.zeros((11, 30)); [Aeq.__setitem__((i, slice(i * 6, i * 6 + 6)), 1) for i in range(5)]; [Aeq.__setitem__((5 + j, slice(j, 30, 6)), 1) for j in range(6)]
    lp = linprog(cc.ravel(), A_eq=Aeq, b_eq=np.concatenate([nu_, pi2]), method='highs-ds'); Gam = [(q // 6, q % 6) for q in range(30) if lp.x[q] > 1e-12]
    ph = np.full(5, np.inf); ph[0] = 0.
    for _r in range(40):
        for (i, j) in Gam: ph = np.minimum(ph, ph[i] + cc[:, j] - cc[i, j])
    ps = (cc - ph[:, None]).min(0); ok('potentials', abs(nu_ @ ph + pi2 @ ps - lp.fun) < 1e-9)
    Rr = max(np.linalg.norm(xs, axis=1).max(), np.linalg.norm(ys, axis=1).max()); pr = lambda y: y * np.minimum(1, Rr / np.maximum(np.linalg.norm(y, axis=-1, keepdims=True), 1e-12)); fd = lambda y: np.max(ph - .5 * ((xs[None] - pr(y)[:, None])**2).sum(-1), axis=1)
    Y = rng.normal(size=(20000, 2)) * 2; fy = fd(Y); ok('dual function', all((fy + .5 * ((xs[i] - Y)**2).sum(1)).min() >= ph[i] - 1e-9 for i in range(5)) and (fd(ys) <= -ps + 1e-9).all())
# sp-anal: the algebra in the Novikov argument
for a_ in (.2, .7, .95): ok('novikov exponents', abs(a_**2 + (1 - a_**2) * a_ / (1 + a_) - a_) < 1e-12 and abs((1 - a_**2) * 2 * a_ / (1 + a_) - 2 * a_ * (1 - a_)) < 1e-12)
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
