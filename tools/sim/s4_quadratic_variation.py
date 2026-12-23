#!/usr/bin/env python3
"""Reproducible test for Module S4, Problem S4.7.

On nested uniform grids built from the same Brownian paths, the mean squared error of Q_n = sum (dW)^2 as an
estimate of T is 2 T^2 / n, and the left-endpoint sum for the integral of W against itself misses (W_T^2 - T)/2
by T^2 / (2n) in mean square (Theorem S4.6). The test passes when every simulated value is within three standard
errors of the prediction.

Recorded run: seed 20261221, T = 1, 20000 paths, finest grid 1024 steps, grids n = 16, 64, 256, 1024.
Expected output for E[(Q-T)^2]: 0.127432, 0.031806, 0.007777, 0.001945 (standard errors 0.001501, 0.000333,
0.000079, 0.000020).
"""
import sys
import numpy as np

SEED, T, M, NFINE = 20261221, 1.0, 20000, 1024
rng = np.random.default_rng(SEED)
dW = rng.normal(0.0, np.sqrt(T / NFINE), size=(M, NFINE))
WT = dW.sum(axis=1)
ok = True
print("n | E[(Q-T)^2] simulated | std.err | analytic 2T^2/n | z | left-sum error simulated | analytic T^2/(2n)")
for n in (16, 64, 256, 1024):
    inc = dW.reshape(M, n, NFINE // n).sum(axis=2)          # increments on the coarser grid, same paths
    W = np.concatenate([np.zeros((M, 1)), np.cumsum(inc, axis=1)], axis=1)
    Q = (inc ** 2).sum(axis=1)
    L = (W[:, :-1] * inc).sum(axis=1)
    R = (W[:, 1:] * inc).sum(axis=1)
    assert np.allclose(R - L, Q) and np.allclose(0.5 * (L + R), 0.5 * WT ** 2)
    e2 = (Q - T) ** 2
    se = e2.std(ddof=1) / np.sqrt(M)
    an = 2 * T ** 2 / n
    eL = ((L - 0.5 * (WT ** 2 - T)) ** 2).mean()
    z = (e2.mean() - an) / se
    ok = ok and abs(z) <= 3 and abs(eL - T ** 2 / (2 * n)) <= 3 * se / 4
    print(f"{n} | {e2.mean():.6f} | {se:.6f} | {an:.6f} | {z:+.2f} | {eL:.6f} | {T**2/(2*n):.6f}")
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
