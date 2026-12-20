import numpy as np
from fractions import Fraction as F
ok=True
def chk(name,cond):
    global ok
    if not cond: ok=False
    print(('ok  ' if cond else 'FAIL'),name)
n=np.linalg.norm; A=np.array
# worked example docs
u,v,w=A([2,0,1.]),A([4,0,2.]),A([1,2,2.])
chk('docs lengths',np.allclose([n(u)**2,n(v)**2,n(w)],[5,20,3]))
chk('docs dist',np.allclose([n(u-v)**2,n(u-w)**2],[5,6]))
chk('docs cos',np.isclose(u@v/(n(u)*n(v)),1) and abs(u@w/(n(u)*n(w))-0.60)<0.005 and u@w==4)
# B3.1
a,b,c=A([1,2,2.]),A([2,1,-2.]),A([3,0,4.])
chk('B3.1',np.allclose([n(a),n(b),n(c)],[3,3,5]) and np.isclose(n(a-c)**2,12) and a@b==0 and a@c==11 and np.isclose(n(a+c)**2,56))
# B3.3
a,b=A([1,2,3.]),A([3,2,1.]); chk('B3.3a',a@b==10 and np.isclose(n(a)*n(b),14))
b=A([2,4,6.]); chk('B3.3b',a@b==28 and np.isclose(n(a)*n(b),28))
# B3.4
x=A([3,-4,0.]); chk('B3.4',abs(x).sum()==7 and n(x)==5 and abs(x).max()==4)
# opening s2 / onb
a1,a2,a3=A([1,2,2.]),A([2,1,-2.]),A([2,-2,1.])
chk('s2 open',a1@a2==0 and a1@a3==0 and a2@a3==0 and all(np.isclose(n(t),3) for t in (a1,a2,a3)))
x=A([3,3,3.]); chk('onb',np.allclose([a1@x/3,a2@x/3,a3@x/3],[5,1,1]) and x@x==27)
chk('retr s2',np.allclose([A([1,1])@A([4,2])/2,A([1,-1])@A([4,2])/2],[3,1]))
# B3.7
a,b,c=A([1,1,0.]),A([1,-1,2.]),A([1,-1,-1.]); chk('B3.7',a@b==0 and a@c==0 and b@c==0 and np.allclose([a@a,b@b,c@c],[2,6,3]))
# B3.8
q1,q2=A([3,4.])/5,A([-4,3.])/5; x=A([5,10.]); chk('B3.8',np.allclose([q1@x,q2@x],[11,2]) and x@x==125)
# B3.10c
chk('B3.10c',A([1,2,2])@A([2,1,-2])==0 and A([1,2,2])@A([2,-2,1])==0)
# B3.12
X=A([[1,1,1,1],[1,-1,1,-1],[1,1,-1,-1.]]).T; y=A([6,2,4,0.])
chk('B3.12',np.allclose(X.T@X,4*np.eye(3)) and np.allclose(X.T@y/4,[3,2,1]) and np.allclose(X@A([3,2,1.]),y))
# Session 3 opening
b=A([2,3.]); 
chk('s3 open',np.allclose([n(b-A([2,2])),n(b-A([3,3])),n(b-A([2.5,2.5]))**2],[1,1,0.5]) and (b-A([2.5,2.5]))@A([1,1])==0)
uu=A([1,1.]); chk('s3 proj',np.allclose(uu*(uu@b)/(uu@uu),[2.5,2.5]))
# mean
y=A([1,3,8.]); chk('mean',y.mean()==4 and ((y-4)**2).sum()==26 and ((y-3)**2).sum()==29 and abs(y-3).sum()==7 and abs(y-4).sum()==8)
# GS example
a1,a2=A([1,1,0.]),A([1,0,1.]); q1=a1/n(a1); r=a2-(q1@a2)*q1; q2=r/n(r)
chk('GS',np.isclose(q1@a2,1/np.sqrt(2)) and np.allclose(r,[.5,-.5,1]) and np.isclose(r@r,1.5) and np.allclose(q2,A([1,-1,2])/np.sqrt(6)))
b=A([1,2,3.]); p=(q1@b)*q1+(q2@b)*q2
chk('retr s3',np.isclose(q1@b,3/np.sqrt(2)) and np.isclose(q2@b,5/np.sqrt(6)) and np.allclose(p,[7/3,2/3,5/3]) and np.allclose(b-p,[-4/3,4/3,4/3]) and np.isclose((b-p)@a1,0) and np.isclose((b-p)@a2,0))
# B3.13
u=A([1,2.]); b=A([3,4.]); p=u*(u@b)/(u@u)
chk('B3.13',np.allclose(p,[2.2,4.4]) and np.allclose(b-p,[.8,-.4]) and np.isclose(n(b-p)**2,.8) and np.isclose(p@p,24.2) and abs(np.sqrt(.8)-0.89)<0.005)
# B3.14
a1,a2=A([1,0,1.]),A([1,1,1.]); q1=a1/n(a1); r=a2-(q1@a2)*q1
b=A([2,3,4.]); q2=r/n(r); p=(q1@b)*q1+(q2@b)*q2
chk('B3.14',np.isclose(q1@a2,np.sqrt(2)) and np.allclose(r,[0,1,0]) and np.isclose(q1@b,3*np.sqrt(2)) and np.isclose(q2@b,3) and np.allclose(p,[3,3,3]) and np.allclose(b-p,[-1,0,1]) and np.isclose((b-p)@a1,0) and np.isclose((b-p)@a2,0))
# B3.17
x=A([1,2,3.]); y=A([2,3,7.]); w=x@y/(x@x); r=w*x-y
chk('B3.17',np.isclose(w,29/14) and np.allclose(r*14,[1,16,-11]) and np.isclose(x@r,0) and np.isclose((y/x).mean(),35/18) and abs(29/14-2.07)<0.005 and abs(35/18-1.94)<0.005)
# S4 opening
P=A([[1,1],[0,0.]]); b=A([0,1.])
chk('s4 open',np.allclose(P@P,P) and np.allclose(P@b,[1,0]) and np.isclose(n(b-P@b)**2,2))
y=A([1,3,8.]); C=np.eye(3)-np.ones((3,3))/3
chk('center',y@y==74 and 3*16==48 and np.isclose((C@y)@(C@y),26) and np.allclose(C@C,C) and np.isclose(np.trace(C),2))
# B3.18
P=np.outer([1,2],[1,2])/5; chk('B3.18',np.allclose(P@P,P) and np.isclose(np.trace(P),1) and np.allclose(P@A([3,4.]),[2.2,4.4]) and np.allclose(25*P@P,[[5,10],[10,20]]))
# B3.19
P=A([[1,1],[0,0.]]); b=A([2,3.]); chk('B3.19',np.allclose(P@b,[5,0]) and np.isclose(n(b-P@b)**2,18) and np.isclose(n(b-A([2,0.])),3) and abs(np.sqrt(18)-4.24)<0.005)
# B3.22
M=A([[1,4],[0,2.]]); S=(M+M.T)/2; K=(M-M.T)/2
chk('B3.22',np.allclose(S,[[1,2],[2,2]]) and np.allclose(K,[[0,2],[-2,0]]) and np.isclose((K*K).sum(),8) and abs(np.sqrt(8)-2.83)<0.005)
# B3.23
y=A([2,4,9.]); chk('B3.23',y.mean()==5 and np.allclose(y-5,[-3,-1,4]) and y@y==101 and 3*25==75 and ((y-5)**2).sum()==26)
X=np.random.default_rng(0).normal(size=(7,3)); Cn=np.eye(7)-np.ones((7,7))/7; xb=X.mean(0)
chk('B3.23b',np.isclose((X*X).sum(),7*xb@xb+((Cn@X)**2).sum()))
# projection facts random
rng=np.random.default_rng(1); Aq=rng.normal(size=(6,3)); Q,_=np.linalg.qr(Aq); P=Q@Q.T
chk('thm pm',np.allclose(P@P,P) and np.allclose(P,P.T) and np.isclose(np.trace(P),3) and np.linalg.matrix_rank(P)==3)
print('ALL OK' if ok else 'SOME FAILED')
