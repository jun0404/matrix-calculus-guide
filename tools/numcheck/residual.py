"""Theorem 62.9 (residual connections): the corrected recursion against simulations of the exact network law, and the numbers on the page.
Also the proofs of Theorems 57.8, 61.6, 62.6 and Proposition 60.7."""
import numpy as np
from math import *
from scipy import integrate
rng = np.random.default_rng(5); n_ok = 0


def ok(name, cond):
    global n_ok
    assert cond, name; n_ok += 1


q = lambda r: ((1 + 2 * r * r) * asin(r) + 3 * r * sqrt(1 - r * r)) / (2 * pi)
def nu(g2, am=0., terms=40000):
    g = sqrt(g2); A2 = (1 + am**2) / 2; A4 = (1 + am**4) / 2
    return (1 - g2) * ((1 - g2) * (3 * A4 / A2**2 - 1) + 4 * g2), 2 * (1 - g2)**2 * ((1 - am**2) / A2)**2 * sum(q(g**m) for m in range(1, terms))
# q is the Hermite series of u|u|/2
u, w = np.polynomial.hermite_e.hermegauss(200); phi = lambda x: exp(-x * x / 2) / sqrt(2 * pi)
from numpy.polynomial import hermite_e as He
s = {k: 2 * integrate.quad(lambda x: .5 * x * x * He.hermeval(x, [0] * k + [1]) / sqrt(factorial(k)) * phi(x), 0, 14, limit=300)[0] for k in range(1, 40, 2)}
for r in (.2, .5, .8): ok('q series', abs(sum(s[k]**2 * r**k for k in s) - q(r)) < 2e-5)
ok('q(1)', abs(q(1) - .75) < 1e-12)
# numbers of Example 62.10, Drills 62.31 and 62.32, Problem 62.5
for g2, e, o, fac in ((.5, 2.25, 3.19, .92), (.9, .41, .99, 3.6), (.99, .040, .107, 34), (.75, 1.06, 2.16, 1.55)):
    a, b = nu(g2); ok('nu(%s)' % g2, abs(a - e) < .006 and abs(b - o) < .006 and abs(5 / (a + b) / fac - 1) < .01)
a, b = nu(.75, .2); ok('leaky', abs(a - 1.035) < 1e-3 and abs(b - 1.840) < 1e-3 and abs(4.556 / (a + b) - 1.6) < .02); ok('sum q', abs(sum(q(.75**(m / 2)) for m in range(1, 4000)) - 4.318) < 1e-3)
ok('small', abs(sum(nu(.9995)) / .0005 - 14.8) < .05); ok('depth', abs(4 / (50 * sum(nu(.99))) * 1000 - 540) < 10)
gs = [i / 100 for i in range(1, 99)]; vals = [sum(nu(g * g, terms=6000)) for g in gs]; ok('maximum', abs(max(vals) - 6.53) < .01 and abs(gs[int(np.argmax(vals))] - .45) < .011); ok('crossing', sum(nu(.555)) > 5 > sum(nu(.565)))
# the recursion of the theorem in general form (Hermite coefficients by quadrature) and the closed form agree
def recursion(sig, CW, Cb, g, K, L):
    V, B, out, KK = 0., np.zeros(24), [0.], 24; xs = np.linspace(-9, 9, 6001); pw = np.exp(-xs**2 / 2); pw /= pw.sum(); H = np.array([He.hermeval(xs, [0] * k + [1]) / sqrt(factorial(k)) for k in range(KK)])
    for _ in range(1, L):
        S = sig(sqrt(K) * xs)**2; G = pw @ S; t = H @ (pw * S); gp = t[2] / (sqrt(2) * K); h = pw @ S**2 - G * G; chi = CW * gp + g * g; K1 = g * g * K + Cb + CW * G
        idx = [k for k in range(1, KK) if k != 2]; V = CW**2 * h + chi**2 * V + 4 * g * g * (chi - g * g) * K * K + 2 * CW * chi * sum(t[k] * B[k] for k in idx)
        rho = g * sqrt(K / K1); B = np.array([0 if k in (0, 2) else rho**k * (chi * B[k] + CW * t[k]) for k in range(KK)]); K = K1; out.append(V)
    return np.array(out)
def simulate(sig, CW, Cb, g, K, L, n, R):
    m2, m4, S2 = np.zeros(L), np.zeros(L), np.zeros(L)
    for _ in range(R // 5000):
        z = sqrt(K) * rng.normal(size=(5000, n))
        for l in range(L):
            z2 = z * z; a = z2.mean(1); m2[l] += a.mean(); m4[l] += (z2 * z2).mean(); S2[l] += (a * a).mean()
            if l + 1 < L: G = Cb + CW * (sig(z)**2).mean(1); z = g * z + np.sqrt(G)[:, None] * rng.normal(size=z.shape)
    r = R // 5000; m2, m4, S2 = m2 / r, m4 / r, S2 / r
    return n * ((S2 - m4 / n) * n / (n - 1) - m2**2)
relu = lambda z: np.maximum(z, 0); g = sqrt(.5); new = recursion(relu, 1., 0., g, 1., 5); even, _ = nu(.5); closed = [0.]
for l in range(1, 5): closed.append(closed[-1] + even + 8 * .25 * sum(q(g**m) for m in range(1, l)))
ok('closed form', np.abs(new - closed).max() < .02)
sim = 2 * simulate(relu, 1., 0., g, 1., 5, 160, 200000) - simulate(relu, 1., 0., g, 1., 5, 80, 400000); ok('rectifier %s %s' % (sim, new), np.abs(sim - new).max() < .35); ok('the old formula fails', abs(sim[4] - 4 * even) > 3)
f = lambda z: np.tanh(z) + .6 * z * (z > 0); new = recursion(f, .5, .3, .6, 1.2, 4); sim = 2 * simulate(f, .5, .3, .6, 1.2, 4, 160, 200000) - simulate(f, .5, .3, .6, 1.2, 4, 80, 400000); ok('general activation %s %s' % (sim, new), np.abs(sim - new).max() < .03 * new.max() + .02)
new = recursion(np.tanh, 1.5, .1, 0., 1., 4); sim = 2 * simulate(np.tanh, 1.5, .1, 0., 1., 4, 160, 200000) - simulate(np.tanh, 1.5, .1, 0., 1., 4, 80, 400000); ok('plain network %s %s' % (sim, new), np.abs(sim - new).max() < .03 * new.max() + .02)
# Theorem 62.6: two neurons, a two-point law for delta
x = np.linspace(-9, 9, 721); dx = x[1] - x[0]
for v in (.002, .004):
    e = sqrt(v); dens = lambda d: np.exp(-x**2 / (2 * (1 + d))) / np.sqrt(2 * pi * (1 + d)); P = .5 * (np.outer(dens(e), dens(e)) + np.outer(dens(-e), dens(-e))); p1 = .5 * (dens(e) + dens(-e)); I = (P * np.log(P / np.outer(p1, p1))).sum() * dx * dx; ok('information %.3g %.3g' % (I, v * v / 8), abs(I / (v * v / 8) - 1) < 12 * v)
# Theorem 61.6 and Proposition 60.7: the exact recursions
c, tpm, tpp = .5, 0., 0.
for l in range(200000):
    psi = acos(min(1, c)); cn = (sin(psi) + (pi - psi) * cos(psi)) / pi; tpm = 1 + cn + (1 - psi / pi) * tpm; tpp = 2 + tpp; c = cn
ok('quarter %.5f' % (tpm / tpp), abs(tpm / tpp - .25) < 2e-3)
K, T = 1., 2.
for l in range(1, 5001):
    zz = sqrt(K) * u; ww = w / w.sum(); G = ww @ np.tanh(zz)**2; T = 1 / (l + 1) + G + (ww @ (1 - np.tanh(zz)**2)**2) * T; K = G
ok('tanh kernel %.4f' % T, abs(T - 1.5) < .004)
print('residual networks and effective theory: %d checks, ALL OK' % n_ok)
