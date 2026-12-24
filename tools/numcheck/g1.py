"""Numerical checks of Module G1 (thresholds, reflection, chaining) and of the experiment code lab.js."""
import itertools, json, math, subprocess, os, sys
from fractions import Fraction as F
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bad = 0
def ok(name, a, b, tol=1e-9):
    global bad
    good = abs(float(a) - float(b)) <= tol; bad += not good
    print(('ok   ' if good else 'FAIL ') + name, float(a), float(b))
def mean(n, K, two=False):
    tot = 0
    for e in itertools.product((1, -1), repeat=n):
        S = [0]
        for x in e: S.append(S[-1] + x)
        if two:
            tot += max(S[j] - S[i] for i in range(n + 1) for j in range(i, n + 1))
        else:
            tot += max(S[k] for k in K)
    return F(tot, n * 2 ** n)
ok('four distinct', mean(4, range(5)), F(19, 64)); ok('first two tied', mean(4, (0, 2, 3, 4)), F(17, 64)); ok('all tied', mean(4, (0, 4)), F(3, 16))
ok('intervals n=2', mean(2, range(3), True), sum([2, 1, 1, 0]) / 8)
ok('intervals n=4', mean(4, range(5), True), F(27, 64))
def exact(n):            # by reflection: P(max >= j) = P(S >= j) + P(S > j)
    c = [math.comb(n, k) for k in range(n + 1)]; p = lambda j: sum(c[k] for k in range(n + 1) if 2 * k - n >= j)
    return F(sum(p(j) + p(j + 1) for j in range(1, n + 1)), 2 ** n)
for n in range(1, 13):
    ok('reflection n=%d' % n, exact(n) / n, mean(n, range(n + 1)))
for n in (1, 2, 5, 30, 200, 1000):
    e = float(exact(n)); assert 0.5 * math.sqrt(n / 3) <= e <= math.sqrt(n), n
    if n <= 200:
        a = sum(math.comb(n, k) * abs(2 * k - n) for k in range(n + 1)) / 2 ** n
        assert a >= math.sqrt(n / 3) - 1e-12
print('ok   bounds of the theorem for n up to 1000, ratio to sqrt(n):', round(float(exact(1000)) / 1000 ** .5, 4), 'limit', round(math.sqrt(2 / math.pi), 4))
s = sum(2 ** -j * math.sqrt(math.log(3 * 4 ** j)) for j in range(1, 200)); print('     chaining sum', round(s, 5), 'times 6', round(6 * s, 3))
js = """
const fs=require('fs');globalThis.document=undefined;eval(fs.readFileSync(process.argv[1],'utf8'));const M=LAB.math;
const out={};out.e4=M.enumerate(4,[0,1,2,3,4]).value;out.t1=M.enumerate(4,[0,2,3,4]).value;out.t2=M.enumerate(4,[0,4]).value;
out.r30=M.recursion(30,[...Array(31).keys()]);out.r12=M.recursion(12,[...Array(13).keys()]);
let u=M.rng(1),a=0,K=[...Array(31).keys()],ok={};K.forEach(k=>ok[k]=1);for(let i=0;i<20000;i++)a+=M.drawMax(u,30,K,ok);out.sim=a/20000;console.log(JSON.stringify(out));
"""
o = json.loads(subprocess.run(['node', '-e', js, os.path.join(ROOT, 'lab.js')], capture_output=True, text=True, check=True).stdout)
ok('lab.js four points', o['e4'], 19 / 64); ok('lab.js tie', o['t1'], 17 / 64); ok('lab.js all tied', o['t2'], 3 / 16)
ok('lab.js recursion n=30', o['r30'], exact(30) / 30, 1e-9); ok('lab.js recursion n=12', o['r12'], exact(12) / 12, 1e-9)
sim = o['sim'] if o['sim'] < 1 else o['sim'] / 30
ok('lab.js simulation n=30 (4 standard errors)', sim, exact(30) / 30, 0.0035)
print('ALL OK' if not bad else '%d FAILED' % bad); sys.exit(bool(bad))
