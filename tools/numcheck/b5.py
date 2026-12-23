"""Numbers printed in Module B5 (br-compact), recomputed."""
import math
from fractions import Fraction as F
ok=True
def chk(name,cond):
    global ok
    if not cond: ok=False
    print(('ok  ' if cond else 'FAIL'),name)
ps=[sum(F(1,2)**k for k in range(n+1)) for n in range(4)]
chk('geo partial sums',ps==[1,F(3,2),F(7,4),F(15,8)])
chk('retrieval s1',1/(1-F(2,3))==3)
chk('B5.1',1/(1-F(1,2))==2 and 1/(1-F(1,3))-1==F(1,2) and 1/(1+F(9,10))==F(10,19) and abs(10/19-0.526)<5e-4 and 9*(1/(1-F(1,10))-1)==1)
chk('B5.2a',all(sum(F(1,k*(k+1)) for k in range(1,n+1))==1-F(1,n+1) for n in range(1,30)))
chk('squares',all(F(1,k*k)<=F(1,k-1)-F(1,k) for k in range(2,200)) and all(sum(F(1,k*k) for k in range(1,n+1))<2 for n in (1,2,5,20)) and abs(math.pi**2/6-1.645)<5e-4)
chk('B5.3c',all(2-sum(F(1,2)**k for k in range(n+1))==F(1,2)**n for n in range(12)))
s5=sum(F(1,math.factorial(k)) for k in range(6))
chk('B5.4',abs(float(s5)-2.7167)<5e-5 and all(F(1,math.factorial(k))<=F(1,2)**(k-1) for k in range(1,30)) and abs(math.e-2.71828)<5e-6)
chk('B5.6',abs(math.log(1000)/math.log(10/9)-65.6)<0.05 and 10*0.9**66<0.01<10*0.9**65 and abs(math.log(1000)/math.log(100/99)-687.3)<0.05 and 100*0.99**688<0.1<100*0.99**687)
chk('B5.7c',all((F(1,k)+2*(1-F(1,k)),1-F(1,k))==(2-F(1,k),1-F(1,k)) for k in range(1,20)))
chk('B5.12b',all(1/(math.e**k+1)<=math.e**-k for k in range(1,40)))
chk('tolerance 3t+1',3*0.02<=0.06)
chk('B5.13',0.04*2.04<0.1 and abs(0.04*2.04-0.0816)<1e-12 and 1.049**2-1>0.1 and abs(1.049**2-1-0.1004)<5e-5 and abs(1.049-1)<0.05)
def M(w):
    data=[(1,-1),(2,1),(4,1)]
    return sum(1 for x,y in data if (1 if x>w else -1)!=y)
chk('B5.18a',[M(w) for w in (0,0.99,1,1.5,1.99,2,3,3.99,4,9)]==[1,1,0,0,0,1,1,1,2,2] and M(1-1e-9)==1 and M(1)==0)
S=lambda w:sum(max(0,1-y*(x-w)) for x,y in [(1,-1),(2,1),(4,1)])
chk('B5.18d',S(1.5)==1.0)
chk('quadratic form',all(abs(2*math.cos(t)**2+2*math.cos(t)*math.sin(t)+2*math.sin(t)**2-(2+math.sin(2*t)))<1e-12 for t in [i/7 for i in range(50)]) and abs(2+2*0.5-3)<1e-12)
chk('h on circle',abs(2/math.sqrt(2)-math.sqrt(2))<1e-12)
chk('B5.19c',max(t/(1+t*t) for t in [i/1000 for i in range(-5000,5001)])==0.5 and min(t/(1+t*t) for t in [i/1000 for i in range(-5000,5001)])==-0.5)
chk('B5.20',math.hypot(3,4)==5 and (3*0.6+4*0.8)==5.0)
f=lambda w:0.5*(2*w-4)**2+0.5*w*w
chk('B5.23a',all(abs(f(w)-(2.5*(w-1.6)**2+1.6))<1e-9 for w in [i/10 for i in range(-30,40)]))
g=lambda w:math.log(1+math.exp(-w))+0.5*w*w
wm=min((i/100000 for i in range(-100000,100000)),key=g)
chk('B5.23c',abs(math.sqrt(2*math.log(2))-1.18)<0.005 and abs(wm-0.40)<0.005)
print('ALL OK' if ok else 'SOME FAILED')
