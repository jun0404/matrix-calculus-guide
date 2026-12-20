"""Numbers printed in Module B4 (br-seq), recomputed."""
import math
from fractions import Fraction as F
ok=True
def chk(name,cond):
    global ok
    if not cond: ok=False
    print(('ok  ' if cond else 'FAIL'),name)
# Session 1 opening
chk('runs',[ (1-2*e)**k for e in (0.25,) for k in range(4)]==[1,0.5,0.25,0.125] and abs((1-1.8)**3+0.512)<1e-12)
chk('1/k tolerances',1/11<0.1<=1/10 and 1/101<0.01<=1/100)
x=lambda k:F(2*k+1,k+3); chk('ex def',all(abs(x(k)-2)==F(5,k+3) for k in range(1,50)))
chk('retrieval',2/201<0.01<=2/200)
chk('B4.1',1/11**2<0.01<=1/10**2 and 0.8**21<0.01<0.8**20 and abs(0.8**20-0.0115)<1e-4 and abs(0.8**21-0.0092)<1e-4 and abs(math.log(100)/math.log(1.25)-20.6)<0.05)
x=lambda k:F(3*k-1,k+2); chk('B4.2',all(abs(x(k)-3)==F(7,k+2) for k in range(1,50)))
x=lambda k:(-1)**k*F(k,k+1); chk('B4.3',all(abs(x(k)-x(k+1))>1 for k in range(1,200)) and all(x(k)>=F(2,3) for k in range(2,100,2)) and all(x(k)<=-F(1,2) for k in range(1,100,2)))
chk('B4.6',abs(3*0.2**4-0.0048)<1e-12 and abs(3*0.2**5-0.00096)<1e-12 and 3*0.2**5<0.001<3*0.2**4)
chk('fig band',0.8**8<0.2<0.8**7 and abs(0.8**8-0.17)<0.005)
# Session 2
xs=[F(2)]
for _ in range(3): xs.append((xs[-1]+2/xs[-1])/2)
chk('root terms',xs==[2,F(3,2),F(17,12),F(577,408)] and abs(float(xs[2])-1.41667)<1e-5 and abs(float(xs[3])-1.414216)<1e-6)
chk('root identities',all(((y+2/y)/2)**2-2==(y-2/y)**2/4 and y-(y+2/y)/2==(y*y-2)/(2*y) for y in xs))
ys=[F(0)]
for _ in range(3): ys.append((ys[-1]**2+3)/4)
chk('B4.9',ys[1]==F(3,4) and abs(float(ys[2])-0.8906)<1e-4 and abs(float(ys[3])-0.9483)<1e-4 and all(ys[i+1]-ys[i]==(ys[i]-1)*(ys[i]-3)/4 for i in range(3)))
z=[4.0]; z.append((z[-1]**2+3)/4); z.append((z[-1]**2+3)/4); chk('B4.9 other start',z[1]==4.75 and abs(z[2]-6.39)<0.005)
# Session 3
xs=[(-1)**k*(1+1/k) for k in range(1,2000)]
s=lambda k:max(xs[k-1:]); t=lambda k:min(xs[k-1:])
chk('envelopes',s(1)==s(2)==1.5 and s(3)==s(4)==1.25 and abs(s(5)-7/6)<1e-12 and t(1)==-2 and abs(t(2)+4/3)<1e-12 and t(2)==t(3) and t(4)==t(5)==-1.2)
w=[0.25]
for _ in range(4): w.append(w[-1]-1 if w[-1]>0 else w[-1]+1)
chk('B4.17a',w==[0.25,-0.75,0.25,-0.75,0.25])
w=[F(1,4)]
for _ in range(5): w.append(w[-1]-F(1,10) if w[-1]>0 else w[-1]+F(1,10))
chk('B4.17b',[float(v) for v in w]==[0.25,0.15,0.05,-0.05,0.05,-0.05])
# Session 4
H=0.0;first=None
for k in range(1,10**6+1):
    H+=1/k
    if first is None and H>=10: first=k
chk('harmonic',abs(H-14.4)<0.05 and first==12367 and 2**18==262144)
x=[0.0]
for _ in range(4): x.append(1/(2+x[-1]))
L=math.sqrt(2)-1
chk('ex fix',[round(v,5) for v in x]==[0,0.5,0.4,0.41667,0.41379] and abs(L-0.41421)<1e-5 and abs((2/3)*0.25**4-0.0026)<1e-4 and abs(abs(x[4]-L)-0.0004)<5e-5)
chk('ex fix bound holds',all(abs(x[k-1]-L)<=(2/3)*0.25**(k-1)+1e-15 for k in range(1,6)))
y=[F(1)]
for _ in range(9): y.append(1/(1+y[-1]))
Lg=(math.sqrt(5)-1)/2
chk('B4.20',y[:5]==[1,F(1,2),F(2,3),F(3,5),F(5,8)] and y[9]==F(55,89) and abs(0.9*(4/9)**8-0.0014)<5e-5 and abs(0.9*(4/9)**9-0.0006)<5e-5 and 0.9*(4/9)**9<0.001<0.9*(4/9)**8 and abs(abs(float(y[9])-Lg)-0.00006)<1e-5 and abs(Lg-0.61803)<1e-5 and abs(float(y[9])-0.61798)<1e-5)
chk('B4.20 bound holds',all(abs(float(y[k-1])-Lg)<=0.9*(4/9)**(k-1) for k in range(1,11)))
chk('B4.22',abs(1-0.19-0.81)<1e-12 and abs(1-1.9+0.9)<1e-12 and abs(math.log(1000)/math.log(11/9)-34.4)<0.05 and (9/11)**35<0.001<(9/11)**34)
import numpy as np
et=np.linspace(-1,3,400001); m=np.maximum(abs(1-et),abs(1-10*et)); chk('B4.22c',abs(m.min()-9/11)<1e-5 and abs(et[m.argmin()]-2/11)<1e-4)
print('ALL OK' if ok else 'SOME FAILED')
