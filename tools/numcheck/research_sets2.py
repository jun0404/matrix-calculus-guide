# second part, run by research_sets.py: Modules 83, 89, 79, 80, 73
y = np.r_[np.ones(5), np.zeros(5), np.ones(6), np.zeros(4)]; p = np.r_[np.full(10, .3), np.full(10, .7)]
c('83.1', [abs((y-p)[:10].sum())+abs((y-p)[10:].sum()), ((y-p)**2).mean(), .5*(.04+.01), .5*(.25+.24)], [3, .27, .025, .245], 1e-9)
rng = np.random.default_rng(5); T = 400; pt = rng.integers(0, 6, T)/5; yt = rng.integers(0, 2, T); cal = sw = 0
for v in np.unique(pt): m = pt == v; cal += abs((yt[m]-v).sum()); sw += ((pt[m]-yt[m])**2).sum()-((yt[m].mean()-yt[m])**2).sum()
c('83.2', cal <= sqrt(T*sw)+1e-9, 1); c('83.2 id', sw, sum((pt == v).sum()*(v-yt[pt == v].mean())**2 for v in np.unique(pt)), 1e-9)
yt = (pt < .5)*1.0; c('83.3', sum(abs((yt[pt == v]-v).sum()) for v in np.unique(pt)) >= T/2, 1)
c('83.5', [.5*(.7+.4), .5*(.6+.4), .5*(min(.7, .9)+min(.7, .1))], [.55, .5, .4], 1e-9)
w, h = .8, 1.959964*sqrt(.2); cov = lambda t: st.norm.cdf((t+h-w*t)/(w/2))-st.norm.cdf((t-h-w*t)/(w/2))
c('89.1', [h, cov(0), cov(2), h/.4], [.877, .972, .883, 2.19], 2e-3); c('89.2', ig.quad(lambda t: cov(t)*st.norm.pdf(t), -12, 12)[0], .95, 1e-5)
kl = lambda p, q: p*log(p/q)+(1-p)*log((1-p)/(1-q)); c('89.3', [kl(.5, .3), kl(.5, .6)], [.0872, .0204], 1e-4); c('89.3b', exp(100*(kl(.5, .3)-kl(.5, .6))), 794, 1)
d = 400000; cc = 2.0; th = np.full(d, sqrt(cc)); X = th+rng.normal(size=d); t2 = (X**2).mean()-1; ww = t2/(1+t2); c('89.4', [t2, ww, ((ww*X-th)**2).mean()], [2, 2/3, 2/3], .02)
A = np.array([[1, 0], [1, 1.]]); yy = np.array([2, 1.]); w1 = .5*A.T@yy; w2 = w1-.5*A.T@(A@w1-yy)
c('79.1', np.r_[w1, w2, np.linalg.solve(A, yy), np.linalg.eigvalsh(A.T@A/2)[0]], [1.5, .5, 1.25, 0, 2, -1, .191], 1e-3)
c('79.3', [5/25, 29/25, 1/(4+1/25), 1.16/(1/(4.04))], [.2, 1.16, .248, 4.7], .02)
dd, n = 10, 20; m2 = np.mean([np.trace((lambda G: (G.T@G/n)@(G.T@G/n))(rng.normal(size=(n, dd))))/dd for _ in range(20000)]); c('79.4', [m2, 1/1.55, 1-1/1.55], [1.55, .645, .355], .01)
pj = rng.dirichlet(np.full(50, .3)); n = 30; q = pj*(1-pj)**(n-1); sim = np.mean([(np.bincount(rng.choice(50, n, p=pj), minlength=50) == 1).sum()/n for _ in range(40000)]); c('80.5', sim, q.sum(), 5e-3)
c('73.1', [50/49, 98/1, 49], [1.02, 98, 49], .01)
def m4sim(draw, m4):
    n, d = 30, 20; return np.mean([np.trace(np.linalg.matrix_power((lambda X: X.T@X/n)(draw((n, d))), 2))/d for _ in range(20000)]), 1+(d-1)/n+(m4-1)/n
a, b = m4sim(lambda s: rng.choice([-1., 1.], s), 1); c('73.2 signs', a, b, .01); a, b = m4sim(lambda s: rng.normal(size=s), 3); c('73.2 normal', a, b, .015)
G = rng.normal(size=(8000, 2000)); G[:, 0] *= sqrt(2); W, V = np.linalg.eigh(G.T@G/8000); c('73.3', [W[-1], V[0, -1]**2], [2.5, .6], .05); c('73.3 angle', degrees(acos(sqrt(.6))), 39.2, .1)
gq = lambda a: 2*((1+a*a)*st.norm.cdf(-a)-a*st.norm.pdf(a)); fr = lambda a: .05*(1+a*a)+.95*gq(a); c('73.5', [gq(1), gq(2), gq(3), fr(1), fr(2), fr(3)], [.151, .0115, .0004, .243, .261, .5], 1e-3)
o = op.minimize_scalar(fr, bounds=(0, 4), method='bounded'); c('73.5 best', [o.x, o.fun], [1.40, .204], 2e-3)
exec(open(__file__.replace('research_sets.py', 'research_sets3.py')).read()) if __import__('os').path.exists(__file__.replace('research_sets.py', 'research_sets3.py')) else None
