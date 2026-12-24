"""Numbers and formulas of Module G15 and of the tasks "What can I now prove?". Seeds and tolerances are written next to each check."""
import contextlib, io, itertools, math, os, re, sys
import numpy as np

ok = True
def check(name, got, want, tol):
    global ok
    good = abs(got - want) <= tol; ok &= good
    print('%-62s %.6f  expected %.6f  tolerance %.1e  %s' % (name, got, want, tol, 'ok' if good else 'WRONG'))
Phi = lambda z: .5 * (1 + math.erf(z / math.sqrt(2)))
rng = np.random.default_rng(20261224)

# Seminar 1
K, n = 1., 1e6
e = np.linspace(1e-4, .2, 400001); check('one cover: minimum of eps + sqrt(2K/(eps n))', (e + np.sqrt(2 * K / (e * n))).min(), 3 * (K / (2 * n)) ** (1 / 3), 1e-7)
for g, s in ((1., 2 / 3), (.5, .3), (1.5, 0.)):                    # condition (17), gamma < 2
    m = (2 + (1 - s) * g) / (s + (1 - s) * g); check('moment condition gamma=%.1f s=%.2f' % (g, s), (2 - s) / (1 - 1 / m) + s * g, 2 + g, 1e-12)
for g, s in ((2., .5), (4., .2)):
    m = g / (g - 1); check('moment condition gamma=%.1f s=%.2f' % (g, s), (2 - s) / (1 - 1 / m) + s * g, 2 * g, 1e-12)
# Seminar 2
check('coverage at the boundary', Phi(.96) - Phi(-2.96), .830, 5e-4)
N, reps, hit, mean = 4000, 4000, 0, []
for _ in range(reps):
    U, V, rho = rng.standard_normal(N), rng.standard_normal(N), rng.choice([-1., 1.], N); a = N ** -.25
    t = ((V - a * rho) * (U - a * rho)).sum() / ((V - a * rho) ** 2).sum(); hit += abs(t) <= 1.96 / math.sqrt(N); mean.append(math.sqrt(N) * t)
check('simulated coverage, n=4000, 4000 repetitions', hit / reps, .830, .03); check('simulated shift', np.mean(mean), 1 / (1 + N ** -.5), .06)
# the third-order score: exact expectation over a discrete law. V skewed with mean 0, X uniform on 4 points
p = np.array([.2, .8]); v = np.array([2., -.5]); tau2 = (p * v ** 2).sum(); kap = (p * v ** 3).sum(); th = .7
dm, dl = np.array([.1, -.2, .05, .15]), np.array([-.1, .3, .2, -.05])
def chi(theta): return sum(.25 * p[j] * ((v[j] - dm[x]) ** 2 - tau2) * (th * v[j] - dl[x] - theta * (v[j] - dm[x])) for x in range(4) for j in range(2))
check('mean 0 of the test law', (p * v).sum(), 0, 1e-15); check('third-order score at theta_0', chi(th), ((th * dm - dl) * dm ** 2).mean(), 1e-14)
check('its derivative', (chi(1.) - chi(0.)), -kap + 2 * tau2 * dm.mean() + (dm ** 3).mean(), 1e-13)
# Seminar 3
n_, k_ = 30, 5; tr = np.mean([np.trace(np.linalg.inv((lambda A: A.T @ A)(rng.standard_normal((n_, k_))))) for _ in range(4000)])
check('E tr (X^T X)^-1 is at least k/n (value k/(n-k-1))', tr, k_ / (n_ - k_ - 1), 3e-3); ok &= tr >= k_ / n_
check('noise cost of the tail', 4 * 100 / 404000, .00099, 1e-5)
# Seminar 4: the error formula against simulation, d=2, test law with another covariance
L, Lt, N4, M = np.diag([1., .5]), np.array([[1.5, .3], [.3, .4]]), 6, 5
G = (1 + 1 / N4) * L + np.trace(L) / N4 * np.eye(2); A = np.linalg.inv(G); w = np.array([.8, -1.2]); s = .5
R = 200000; C = np.linalg.cholesky(Lt)
x = rng.standard_normal((R, M, 2)) @ C.T; y = x @ w + s * rng.standard_normal((R, M)); xq = rng.standard_normal((R, 2)) @ C.T; yq = xq @ w + s * rng.standard_normal(R)
sim = ((np.einsum('ri,ij,rj->r', xq, A, np.einsum('rm,rmj->rj', y, x) / M) - yq) ** 2)
Sig = (w @ Lt @ w + s ** 2) * Lt + np.outer(Lt @ w, Lt @ w); D = (A @ Lt - np.eye(2)) @ w
f = s ** 2 + np.trace(A.T @ Lt @ A @ Sig) / M + D @ Lt @ D
check('error on a new task, 200000 prompts', sim.mean(), f, 4 * sim.std() / math.sqrt(R))
T = np.trace(L); a = w; P = np.linalg.matrix_power; Gi = np.linalg.inv(G)
check('the three terms of Theorem 4.2', (a @ Gi @ Gi @ P(L, 3) @ a + 2 * T * a @ Gi @ Gi @ P(L, 2) @ a + T ** 2 * a @ Gi @ Gi @ L @ a) / N4 ** 2, (lambda d: d @ L @ d)((Gi @ L - np.eye(2)) @ a), 1e-13)
Rv = lambda v, M: v * (v / 1.2 - 1) ** 2 + 2 * v ** 3 / (1.44 * M)
check('changed variance v=1', Rv(1, 10), .167, 5e-4); check('changed variance v=4', Rv(4, 10), 30.67, 5e-3)
# Seminar 5
kl = lambda V: .5 * (1 / V - 1 + math.log(V))
for h in (.1, .02):
    for nm, q, b, V, c in (('DDPM', math.exp(-h), math.exp(2 * h) - 1, math.exp(2 * h), 1), ('frozen', 2 - math.exp(h), math.exp(2 * h) - 1, (math.exp(h) + 1) / (3 - math.exp(h)), .25), ('Euler', 1 - h, 2 * h, 1 / (1 - h / 2), 1 / 16)):
        W = 1.
        for _ in range(5000): W = q * q * W + b
        check('%s h=%.2f stationary variance' % (nm, h), W, V, 1e-10); check('%s h=%.2f divergence / h^2' % (nm, h), kl(V) / h ** 2, c, .8 * h)
# Capstone: the listing in the lesson is run as it stands
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'course', 'core', 'g-sem.txt'), encoding='utf-8').read()
code = re.search(r'(?ms)^:code [^\n]*\n(.*?)^:', src).group(1); out = io.StringIO()
with contextlib.redirect_stdout(out): exec(code, {})
rows = [[float(z) for z in ln.split()] for ln in out.getvalue().split('\n') if ln.strip()]; tab = re.findall(r'(?m)^(50|200|800) \| ([\d.]+) \| [\d.]+ \| ([\d.]+) \|', src)
for r_, t in zip(rows, tab): check('table n=%s' % t[0], abs(r_[1] - float(t[1])) + abs(r_[2] - float(t[2])), 0, 1.1e-4)
n3 = 7; val = []
for _ in range(200000 // 100):
    X = np.sort(rng.random((100, n3)), axis=1); val.append((X[:, 0] / 3 + 2 / 3 * (X[:, -1] - X[:, 0]) + 1 - X[:, -1]).mean())
check('random points: mean of the variance term, n=7', np.mean(val), 2 / 3, 2e-3)
nn, tt = 40, 3.; X = np.arange(1, nn + 1) / nn; Km = np.minimum.outer(X, X); mu = np.sort(np.linalg.eigvalsh(Km))[::-1]
check('eigenvalues of min(i,j)/n', np.abs(mu - 1 / (4 * nn * np.sin((2 * np.arange(1, nn + 1) - 1) * np.pi / (4 * nn + 2)) ** 2)).max(), 0, 1e-12)
# tasks of the research modules
ai, r = rng.normal(size=6), rng.normal(size=6)
def F(d): q = np.exp(d * ai); return (q / q.sum() * r).sum()
for d in (.3, .05):
    left = abs((F(d) - F(-d)) / (2 * d) - ((ai - ai.mean()) * r).mean()); right = 5 / 6 * d * d * np.ptp(ai) ** 3 * abs(r).max(); ok &= left <= right; print('two softmax heads, delta=%.2f: difference %.5f, bound %.5f  %s' % (d, left, right, 'ok' if left <= right else 'WRONG'))
lam = np.linspace(1e-5, 1, 200001)
for k in (1, 5, 50): b = (lam / 2 * (1 - lam) ** (2 * k)).max(); ok &= b <= 1 / (4 * k); print('anytime k=%d: worst value %.6f, bound %.6f' % (k, b, 1 / (4 * k)))
mb, nb, vj = 10, 500, (np.arange(10) + .5) / 10; c = []
for _ in range(4000):
    nj = rng.multinomial(nb, np.ones(mb) / mb); c.append((nj / nb * np.abs(rng.binomial(nj, vj) / np.maximum(nj, 1) - vj)).sum())
ok &= np.mean(c) <= .5 * math.sqrt(mb / nb); print('measured calibration error %.4f, bound %.4f' % (np.mean(c), .5 * math.sqrt(mb / nb)))
u = np.linspace(-8, 8, 400001)
for k in (1, 2): check('integral of exp(-u^%d)' % (2 * k), np.exp(-u ** (2 * k)).sum() * (u[1] - u[0]), math.gamma(1 / (2 * k)) / k, 1e-8)
print('ALL OK' if ok else 'PROBLEM'); sys.exit(not ok)
