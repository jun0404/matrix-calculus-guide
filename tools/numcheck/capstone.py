"""Numbers of the capstone in Module G15 (course/core/g-sem.txt). Exact risks by linear algebra, one simulation with a fixed seed."""
import numpy as np

def risks(n, sigma, tau, grid=20000):
    """Squared bias and variance of the mean squared error on [0,1], points i/n, kernel min(s,t), target sin(2 pi x)."""
    x = np.arange(1, n + 1) / n
    g = (np.arange(grid) + .5) / grid
    K = np.minimum.outer(x, x)
    A = np.linalg.solve(K + tau * np.eye(n), np.minimum.outer(x, g)).T
    bias = np.mean((A @ np.sin(2 * np.pi * x) - np.sin(2 * np.pi * g)) ** 2)
    return bias, sigma ** 2 * np.mean((A ** 2).sum(1))

if __name__ == '__main__':
    sigma, ok = .5, True
    for n in (50, 200, 800):
        tau = n ** (1 / 3) / 20
        b0, v0 = risks(n, sigma, 0.)
        b1, v1 = risks(n, sigma, tau)
        bound = tau * 2 * np.pi ** 2 / (2 * n) + 2 * sigma ** 2 * (1 + 3 * np.sqrt(n / tau)) / n + 8 * 2 * np.pi ** 2 / n ** 2 + 4 * sigma ** 2 / (n * tau)
        formula = sigma ** 2 * (2 / 3 - 1 / (3 * n))
        print(n, 'interpolation %.4f' % (b0 + v0), 'variance %.4f formula %.4f' % (v0, formula), 'spiky kernel %.4f' % (b1 + v1), 'bound %.4f' % bound)
        ok &= abs(v0 - formula) < 1e-4 and b1 + v1 <= bound
    rng = np.random.default_rng(20261224)
    n, reps = 200, 2000
    x, g = np.arange(1, n + 1) / n, (np.arange(2000) + .5) / 2000
    tau = n ** (1 / 3) / 20
    for t in (0., tau):
        A = np.linalg.solve(np.minimum.outer(x, x) + t * np.eye(n), np.minimum.outer(x, g)).T
        e = [np.mean((A @ (np.sin(2 * np.pi * x) + sigma * rng.standard_normal(n)) - np.sin(2 * np.pi * g)) ** 2) for _ in range(reps)]
        m, s = np.mean(e), np.std(e) / np.sqrt(reps)
        ex = sum(risks(n, sigma, t))
        print('simulation n=200 tau=%.4f mean %.4f standard error %.4f exact %.4f' % (t, m, s, ex))
        ok &= abs(m - ex) < 4 * s + 1e-4
    print('ALL OK' if ok else 'PROBLEM')
