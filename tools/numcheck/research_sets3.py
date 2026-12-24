# third part: Modules 75, 74, 76, 77, 78
E = lambda f: ig.quad(lambda z: f(z)*st.norm.pdf(z), -14, 14, points=[0], limit=200)[0]
c('75.1', [E(lambda z: z*max(z, 0)), E(lambda z: abs(z)*(z*z-1)), E(lambda z: cos(z)*(z*z-1)), E(lambda z: z*(z*z+z**3)), 1000*log(1000)/6900], [.5, sqrt(2/pi), -exp(-.5), 3, 1.0], 2e-3)
c('75.3', E(lambda z: (z**3-3*z)**2*(z*z-1)), 36, 1e-4)
c('74.1', [1+(exp(12.25)-1)/1e6, 1e6*st.norm.sf(5.5), st.norm.cdf(-2.5), sqrt(2*log(1e6))], [1.21, .019, .0062, 5.26], 4e-3)
n = 400; k = np.arange(n+1); S = 2*k-n; pm = st.binom.pmf(k, n, .5); c('74.2', [(pm*(S**2-n)).sum(), (pm*(S**2.0-n)**2).sum()/(2*n*n-2*n)], [0, 1], 1e-8)
lam = .6; c('74.2b', [E(lambda g: exp(lam**2/2*(g*g-1))), (pm*np.exp(lam**2/2*(S**2/n-1))).sum()], [exp(-lam**2/2)/sqrt(1-lam**2)]*2, 5e-3)
N = [comb(1000, k)*2.0**(-comb(k, 2)) for k in (14, 15, 16)]; c('74.3', [N[0]/4200, N[1]/17, N[2]/.032], [1, 1, 1], .02); c('74.3b', comb(1000, 20)/3e41, 1, .15)
n = 2000; k = np.arange(n+1); pm = st.binom.pmf(k, n, .5); c('74.4', (pm*((2*k-n)/sqrt(n))**6).sum(), 15, .05); c('74.5', .99**500, .0066, 1e-4)
c('76.1', [-log10(.8), .256*.8, .22/.3, .156/.22, .256*.8**4, .1+.156*.72**4], [.0969, .205, .733, .709, .105, .142], 1e-3)
al, be = .75, .5
def best(C): r = op.minimize_scalar(lambda u: exp(-al*u)+(exp(u)/C)**be, bounds=(0, log(C)), method='bounded'); return exp(r.x), r.fun
a1, a2 = best(1e8), best(1e10); c('76.2', [log(a2[0]/a1[0])/log(100), -log(a2[1]/a1[1])/log(100), 10**-.3], [.4, .3, .5], 5e-3)
def bs(n): r = op.minimize_scalar(lambda u: exp(-.5*u)+exp(u/1.5)/n, bounds=(0, 40), method='bounded'); return r.x, r.fun
b1, b2 = bs(1e6), bs(1e8); c('76.3', [(b2[0]-b1[0])/log(100), -log(b2[1]/b1[1])/log(100)], [1.5/1.75, .75/1.75], 1e-4)
c('76.5', [100**-1.5, 600**(1/1.5)], [.001, 71], .3)
k = np.arange(1, 101); rr = lambda t: (k**-1.75*np.exp(-2*k**-1.5*t)).sum(); c('76.5 slope', [-log(rr(100)/rr(20))/log(5) > .4, -(log(rr(9000))-log(rr(8000)))/1000], [1, .002], 2e-4)
v = lambda t: 1+3*exp(-2*t)
for T in (.5, 1, 2):
    ph = exp(T-2*ig.quad(lambda t: 1/v(t), 0, T)[0]); s = ig.solve_ivp(lambda s, y: 2*(1-2/v(T-s))*y+2, (0, T), [1.0], rtol=1e-10, atol=1e-12).y[0, -1]; c('77.1', [ph, s], [4*exp(-T)/v(T), 4+(1-v(T))*ph**2], 1e-6)
ph = 4*exp(-1)/v(1); va = 4+(1-v(1))*ph**2; c('77.1c', [v(1), ph, va, 2-sqrt(va), 2-2/sqrt(v(1))], [1.406, 1.047, 3.555, .114, .313], 1e-3)
T = 5; ph = 4*exp(-T)/v(T); c('77.1 large', [(2-2/sqrt(v(T)))/(3*exp(-2*T)), (2-sqrt(4+(1-v(T))*ph**2))/(12*exp(-4*T))], [1, 1], 2e-2)
c('77.3', [tanh(exp(-t)*.5/(1-exp(-2*t))) for t in (1, .1)], [.21, .987], 1e-3); c('77.4', sqrt(.01/2), .0707, 1e-4); c('77.5', [3076/2, 24/2, 40/10], [1538, 12, 4])
s2, t = 2.0, .7; c('78.5', [s2/(1+s2*t)+(s2/(1+s2*t))**2*(t*t*s2+t)], [s2], 1e-12)
c('78.1', [E(lambda z: np.mean([1-tanh(t*x+sqrt(t)*z)**2 for x in (-1, 1)]))+E(lambda z: np.mean([tanh(t*x+sqrt(t)*z)**2 for x in (-1, 1)]))], [1], 1e-8)
f = lambda t: E(lambda z: 1-tanh(t+sqrt(t)*z)**2); f2 = lambda t: E(lambda z: (1-tanh(t+sqrt(t)*z)**2)**2); c('78.2', (f(.701)-f(.699))/.002, -f2(.7), 1e-4); c('78.2c', f(.7) <= 1/(1+.7), 1)
exec(open(__file__.replace('research_sets.py', 'research_sets4.py')).read()) if __import__('os').path.exists(__file__.replace('research_sets.py', 'research_sets4.py')) else None
