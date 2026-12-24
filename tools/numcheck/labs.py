"""Regression tests of the experiments (lab.js) for Problem 79.1 and Theorem 77.2, against independent calculations."""
import json, math, os, subprocess, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); bad = 0
def ok(n, a, b, tol=1e-9):
    global bad
    g = np.allclose(a, b, atol=tol, rtol=0); bad += not g; print('ok   ' if g else 'FAIL ', n, a, b)
js = r"""
const fs=require('fs');eval(fs.readFileSync(process.argv[1],'utf8'));const M=LAB.math,X=[[1,0],[1,1]],y=[2,1],q=[0,1],o={};
o.gd=M.gd(X,y,q,Array(14).fill(1));const G=M.gram(X);o.eig=M.eig2(...G);o.fit=M.exactFit(X,y);
o.a=M.gd(X,y,q,[1/o.eig[0],1/o.eig[1]]).map(s=>s.pred2);o.b=M.gd(X,y,q,[1/o.eig[1],1/o.eig[0]]).map(s=>s.pred2);
o.soft=M.gd([[-1,0],[-2,1]],[3,3],[1,0],[1])[0];
o.div=M.gd(X,y,q,Array(12).fill(2)).map(s=>s.pred2);o.long=M.eig2(...M.gram([[1,0],[3,3]]));o.r1=M.exactFit([[1,1],[2,2]],[1,2]);
const V=(kind,init,solver,v0,T,N,c)=>{const r=M.variances({kind,init,solver,v0,T,N,c});return r.v[N]};
o.sdeN=V('sde','normal','exact',4,1,20,1);o.odeN=V('ode','normal','exact',4,1,20,1);o.sdeE=V('sde','exact','exact',4,1,20,1);o.odeE=V('ode','exact','exact',4,1,20,1);
o.fr=V('sde','normal','frozen',1,0.1,1,1);o.eu=V('sde','normal','euler',1,0.1,1,1);
o.frL=V('sde','normal','frozen',1,8,80,1);o.euL=V('sde','normal','euler',1,8,80,1);
o.sc=V('sde','normal','exact',1,1,20,1.1);o.scO=V('ode','normal','exact',1,1,20,1.1);
o.e10=Math.abs(Math.sqrt(V('ode','normal','euler',4,1,10,1))-2);o.e1000=Math.abs(Math.sqrt(V('ode','normal','euler',4,1,1000,1))-2);
const z=M.normal(M.rng(7));let a=0,b=0,n=200000;for(let i=0;i<n;i++){const x=z();a+=x;b+=x*x}o.nm=a/n;o.nv=b/n;
console.log(JSON.stringify(o));
"""
o = json.loads(subprocess.run(['node', '-e', js, os.path.join(ROOT, 'lab.js')], capture_output=True, text=True, check=True).stdout)
X = np.array([[1., 0], [1, 1]]); y = np.array([2., 1]); q = np.array([0., 1]); w = np.zeros(2); P = []; W = []
for k in range(14):
    w = w + X.T @ (y - X @ w) / 2; W.append(w); P.append(q @ w)
ok('weights', [s['w2'] for s in o['gd']], W); ok('predictions, attention side', [s['pred2'] for s in o['gd']], P); ok('predictions, weight side', [s['predw2'] for s in o['gd']], P)
ok('w1, w2', [o['gd'][0]['w2'], o['gd'][1]['w2']], [[1.5, .5], [1.25, 0]]); ok('0.5 and 0', [o['gd'][0]['pred2'], o['gd'][1]['pred2']], [.5, 0]); ok('exact fit', o['fit'], [2, -1])
r5 = math.sqrt(5); ok('eigenvalues', o['eig'], [(3 + r5) / 4, (3 - r5) / 4])
g = (r5 - 1) / 2; ok('error formula', [P[k - 1] + 1 for k in range(1, 15)], [-g * (-g / 2) ** k + (1 + g) * ((1 + g) / 2) ** k for k in range(1, 15)])
ok('two reciprocal steps', [o['a'][0], o['a'][1], o['b'][0], o['b'][1]], [0.381966, -1, 2.618034, -1], 1e-6)
s = o['soft']; ok('softmax counterexample: linear negative, softmax eta c', [s['pred2'], s['softmax']], [(3 * -1 + 3 * -2) / 2, 3])
ok('divergence, eta 2, 12 layers', o['div'][-1] + 1, -199, .01); ok('long token', o['long'], [9.25693909, 0.24306091], 1e-7); ok('rank one fit', o['r1'], [.5, .5])
vT = 1 + 3 * math.exp(-2); W2 = lambda v: abs(math.sqrt(v) - 2)
ok('W2 random, wrong start', W2(o['sdeN']), 0.114456, 1e-6); ok('W2 deterministic, wrong start', W2(o['odeN']), 0.313305, 1e-6); ok('exact start', [o['sdeE'], o['odeE']], [4, 4], 1e-4)
ok('closed forms', [4 + math.exp(-2) * (4 / vT) ** 2 * (1 - vT), 4 / vT], [o['sdeN'], o['odeN']], 1e-4)
ok('one step, frozen and Euler', [o['fr'], o['eu']], [1.022122, 1.01], 1e-6); E = math.exp(.1)
ok('limits, frozen and Euler', [o['frL'], o['euL']], [(E + 1) / (3 - E), 1 / .95], 1e-6)
m = 1 / 1.2; ok('score 1.1', [o['sc'], o['scO']], [m + (1 - m) * math.exp(-2.4), math.exp(-.2)], 1e-9); print('     T=5:', math.exp(-1), m + (1 - m) * math.exp(-12))
print('     Euler ODE, 10 and 1000 steps:', o['e10'], o['e1000'], ' factors', math.exp(-2) * (4 / vT) ** 2, 4 / vT)
ok('normal generator', [o['nm'], o['nv']], [0, 1], .012)
Phi = lambda x: .5 * (1 + math.erf(x / math.sqrt(2)))
for v in (o['sdeN'], o['odeN']):
    s1 = math.sqrt(v); x = math.sqrt(math.log(4 / v) / (1 / v - .25)); tv = 2 * (Phi(x / s1) - Phi(x / 2))
    t = np.linspace(-40, 40, 2000001); d = np.abs(np.exp(-t * t / 2 / v) / s1 - np.exp(-t * t / 8) / 2) / math.sqrt(2 * math.pi)
    print('     total variation', round(tv, 5), 'numerically', round(float(d.sum() * (t[1] - t[0]) / 2), 5))
print('ALL OK' if not bad else '%d FAILED' % bad); sys.exit(bool(bad))
