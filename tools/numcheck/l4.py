"""Numbers printed in Module L4 (la-det) and in Problem 1.2 placed there, recomputed. The expansion of Theorem L4.5
is implemented as written and compared with numpy, so the proofs' formulas are tested on random matrices too."""
from fractions import Fraction as F
import itertools
import numpy as np
ok=True
def chk(name,cond):
    global ok
    cond=bool(cond)
    if not cond: ok=False
    print(('ok  ' if cond else 'FAIL'),name)
A=np.array
rng=np.random.default_rng(4)
def minor(M,i,j): return [r[:j]+r[j+1:] for k,r in enumerate(M) if k!=i]
def det1(M):                      # Theorem L4.5, exact with Fractions
    M=[[F(x) for x in r] for r in M]
    if len(M)==1: return M[0][0]
    return sum((-1)**j*M[0][j]*det1(minor(M,0,j)) for j in range(len(M)))
def detrow(M,i):                  # Theorem L4.8 along row i
    return sum((-1)**(i+k)*F(M[i][k])*det1(minor(M,i,k)) for k in range(len(M)))
def detcol(M,j):
    return sum((-1)**(k+j)*F(M[k][j])*det1(minor(M,k,j)) for k in range(len(M)))
def adj(M):
    n=len(M); return [[(-1)**(i+j)*det1(minor(M,j,i)) for j in range(n)] for i in range(n)]
def mul(P,Q): return [[sum(F(P[i][k])*F(Q[k][j]) for k in range(len(Q))) for j in range(len(Q[0]))] for i in range(len(P))]
def T(M): return [list(r) for r in zip(*M)]
# Session 1
a1,a2=A([2,1.]),A([1,2.])
h=a2-(a2@a1)/(a1@a1)*a1
chk('S1 opening: base times height',np.allclose(h,A([-1,2])*3/5) and np.isclose(np.linalg.norm(a1)*np.linalg.norm(h),3) and det1([[2,1],[1,2]])==3 and det1([[2,4],[1,2]])==0)
chk('S1 figure corners',[(40+40*x,200-40*y) for x,y in [(2,1),(3,3),(1,2)]]==[(120,160),(160,80),(80,120)])
chk('Worked example 2 by 2',all(det1([[a,b],[c,d]])==a*d-b*c for a,b,c,d in rng.integers(-9,9,size=(30,4)).tolist()))
chk('S1 second question',det1([[0,0,1],[1,0,0],[0,1,0]])==1 and det1([[0,0,1],[0,1,0],[1,0,0]])==-1)
chk('S1 retrieval',det1([[0,1,0],[1,0,0],[0,0,1]])==-1 and det1([[3,0,0],[0,3,0],[0,0,3]])==27)
chk('L4.1',det1([[3,1],[0,2]])==6 and det1([[1,3],[2,0]])==-6 and det1([[1,-2],[2,-4]])==0 and all(np.isclose(np.cos(t)**2+np.sin(t)**2,1) for t in rng.random(5)))
A2=[[0,2,1],[1,1,0],[2,0,1]]
steps=[ [[2,0,1],[1,1,0],[0,2,1]], [[2,0,0],[1,1,F(-1,2)],[0,2,1]], [[2,0,0],[1,1,0],[0,2,2]], [[2,0,0],[1,1,0],[0,0,2]], [[2,0,0],[0,1,0],[0,0,2]] ]
chk('L4.2 column operations',det1(A2)==-4 and det1(steps[0])==4 and all(det1(s)==4 for s in steps) and steps[-1]==[[2,0,0],[0,1,0],[0,0,2]])
chk('L4.3',all(np.isclose(np.linalg.det(c*M),c**4*np.linalg.det(M)) for c,M in [(rng.normal(),rng.normal(size=(4,4))) for _ in range(10)]) and det1([[2,0],[0,2]])==4)
x1,x2,x3=A([1,1,0.]),A([1,0,1.]),A([2,2,0.])
G=lambda u,v:np.linalg.det(np.c_[u,v].T@np.c_[u,v])
chk('L4.4',np.isclose(G(x1,x2),3) and np.isclose(G(x1,x3),0) and all(G(*rng.normal(size=(2,5)))>=-1e-12 for _ in range(20)))
# Session 2
ok2=True
for n in range(1,6):
    for _ in range(15):
        M=rng.integers(-5,6,size=(n,n)).tolist()
        d=det1(M); ok2&=np.isclose(float(d),np.linalg.det(A(M,float)))
        ok2&=det1(T(M))==d
        if n>=2: ok2&=all(detrow(M,i)==d for i in range(n)) and all(detcol(M,j)==d for j in range(n))   # Theorem L4.8 is for n >= 2
        if n>=2:
            N=[r[:] for r in M]; N[1]=N[0][:]; ok2&=det1(N)==0          # two equal rows
            C=[r[:] for r in M]
            for r in C: r[1]=r[0]
            ok2&=det1(C)==0                                              # two equal columns
            ad=adj(M); ok2&=mul(M,ad)==[[d if i==j else 0 for j in range(n)] for i in range(n)] and mul(ad,M)==[[d if i==j else 0 for j in range(n)] for i in range(n)]
        Q=rng.integers(-5,6,size=(n,n)).tolist(); ok2&=det1(mul(M,Q))==d*det1(Q)
chk('Theorems L4.5 to L4.8 and L4.10 on random integer matrices (exact)',ok2)
chk('S2 opening',det1([[3,0],[0,4]])==12 and det1([[-1,0],[0,0]])==0)
chk('Worked example 3 by 3',det1([[1,2,0],[3,1,1],[0,2,4]])==-22)
chk('S2 retrieval',det1([[0,1],[1,0]])==-1 and all(np.isclose(np.linalg.det(A([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])),1) for t in rng.random(5)))
chk('L4.5',det1([[2,0,1],[1,3,2],[1,1,1]])==0 and det1([[1,3,2],[2,0,1],[1,1,1]])==0 and np.allclose((A([2,1,1])+A([0,3,1]))/2,[1,2,1]))
Rq=A([[0,-1],[1,0]])
chk('L4.6',np.allclose(Rq@Rq,-np.eye(2)) and (-1)**3==-1)
W1,W2,W3=A([[2,0],[1,1.]]),A([[1,3],[0,1.]]),A([[0,1],[1,0.]])
chk('L4.7',np.allclose(W2@W1,[[5,3],[1,1]]) and np.allclose(W3@W2@W1,[[1,1],[5,3]]) and np.isclose(np.linalg.det(W3@W2@W1),-2))
Am=A([[1,1],[0,0.]])
chk('L4.8',np.allclose(Am@A([1,-1]),0) and np.allclose(Am.T@A([0,1]),0) and np.isclose(np.linalg.det(np.diag([1e-3,1e3])),1) and np.isclose(np.linalg.det(0.1*np.eye(10)),1e-10)
    and np.allclose(A([[1,1],[0,1]])@A([[1,0],[1,1]]),[[2,1],[1,1]]) and np.allclose(A([[1,0],[1,1]])@A([[1,1],[0,1]]),[[1,1],[1,2]]))
chk('L4.9',np.allclose(np.linalg.inv(A([[2,1],[1,1.]])),[[1,-1],[-1,2]]) and det1([[2,1],[1,1]])==1 and det1([[2,0],[0,1]])==2)
# Session 3
chk('S3 second question',all(abs(np.linalg.det(M-np.diag(M.sum(1))))<1e-9 for M in rng.normal(size=(10,3,3))))
M4=[[2,0,1,3],[0,0,5,0],[1,0,2,1],[4,1,0,2]]
chk('L4.10',det1(M4)==-5 and det1([[2,0,3],[1,0,1],[4,1,2]])==1)
Tri=[[2,1,0],[1,2,1],[0,1,2]]
chk('L4.11',det1(Tri)==4 and adj(Tri)==[[3,-2,1],[-2,4,-2],[1,-2,3]] and mul(Tri,[[1],[-1],[1]])==[[1],[0],[1]] and det1([[2,1,0],[1,0,1],[0,1,2]])==-4)
chk('Worked example: 2 by 2 adjugate and Cramer',adj([[3,1],[1,2]])==[[2,-1],[-1,3]] and det1([[5,1],[5,2]])/5==1 and det1([[3,5],[1,5]])/5==2)
x=A([0,1,2.]); y=A([1,3,4.]); n=3
Dl=n*(x@x)-x.sum()**2
chk('L4.12',np.isclose(Dl,6) and np.isclose((n*(x@y)-x.sum()*y.sum())/Dl,1.5) and np.isclose(((x@x)*y.sum()-x.sum()*(x@y))/Dl,7/6) and np.isclose(Dl,n*np.sum((x-x.mean())**2)) and np.isclose(x@y,11))
I2=np.eye(2); Mb=np.block([[I2,I2],[I2,2*I2]])
chk('L4.13',np.isclose(np.linalg.det(np.block([[A([[1,2],[3,4.]]),rng.normal(size=(2,2))],[np.zeros((2,2)),A([[2,0],[1,3.]])]])),-12) and np.isclose(np.linalg.det(Mb),1) and 1*4-1*1==3
    and np.isclose(np.linalg.det(2*I2-I2@np.linalg.inv(I2)@I2),1))
ok2=True
for _ in range(30):
    k,m=rng.integers(1,4,size=2); Ab,Bb,Cb,Db=rng.normal(size=(k,k)),rng.normal(size=(k,m)),rng.normal(size=(m,k)),rng.normal(size=(m,m))
    ok2&=np.isclose(np.linalg.det(np.block([[Ab,Bb],[np.zeros((m,k)),Db]])),np.linalg.det(Ab)*np.linalg.det(Db)) and np.isclose(np.linalg.det(np.block([[Ab,np.zeros((k,m))],[Cb,Db]])),np.linalg.det(Ab)*np.linalg.det(Db))
    ok2&=np.isclose(np.linalg.det(np.block([[Ab,Bb],[Cb,Db]])),np.linalg.det(Ab)*np.linalg.det(Db-Cb@np.linalg.inv(Ab)@Bb))
chk('Proposition L4.11 and the Schur complement remark',ok2)
# Session 4
ok2=True
for n in range(1,7):
    for _ in range(10):
        M=rng.normal(size=(n,n)); c=np.poly(M)          # coefficients of det(tI-M)
        ok2&=np.isclose(c[0],1) and np.isclose(c[1],-np.trace(M)) and np.isclose(c[-1],(-1)**n*np.linalg.det(M))
        P=rng.normal(size=(n,n)); ok2&=np.allclose(np.poly(np.linalg.inv(P)@M@P),c,atol=1e-6)
chk('Theorem L4.14 on random matrices',ok2)
ok2=True
for n in range(1,6):
    M=rng.normal(size=(n,n)); M=M+M.T; w=np.linalg.eigvalsh(M)
    ok2&=np.allclose(np.poly(M),np.poly(w)) and np.isclose(np.trace(M),w.sum()) and np.isclose(np.linalg.det(M),np.prod(w))
chk('Theorem L4.15 on random symmetric matrices',ok2)
chk('S4 opening and L4.16',np.allclose(np.poly(np.eye(2)),[1,-2,1]) and np.allclose(np.poly(A([[1,1],[0,1.]])),[1,-2,1]))
chk('S4 retrieval',np.allclose(np.poly([1,2,3]),[1,-6,11,-6]))
chk('L4.14',np.allclose(np.poly(A([[2,1,0],[1,2,0],[0,0,5.]])),np.poly([1,3,5])) and np.allclose(np.poly(A([[1,4,7],[0,2,5],[0,0,3.]])),np.poly([1,2,3])) and np.allclose(np.poly(A([[0,-1],[1,0.]])),[1,0,1])
    and det1([[2,1,0],[1,2,0],[0,0,5]])==15)
B=rng.normal(size=(3,3)); C=rng.normal(size=(3,3))
chk('Problem 1.2',np.allclose(np.sort_complex(np.linalg.eigvals(B)),np.sort_complex(np.linalg.eigvals(B.T))) and np.allclose(np.sort_complex(np.linalg.eigvals(B@C)),np.sort_complex(np.linalg.eigvals(C@B))))
X=A([[1,0,0],[1,1,0],[0,1,1],[0,0,1.]])
chk('L4.15',np.isclose(np.linalg.det(X.T@X),4) and np.isclose((2+np.sqrt(2))*2*(2-np.sqrt(2)),4) and all(np.linalg.eigvalsh(Z.T@Z).min()>-1e-9 for Z in rng.normal(size=(20,5,3)))
    and abs(np.linalg.det(np.c_[X,X[:,0]+X[:,1]].T@np.c_[X,X[:,0]+X[:,1]]))<1e-9)
Q1=np.linalg.qr(rng.normal(size=(3,3)))[0]; Q2=np.linalg.qr(rng.normal(size=(3,3)))[0]; L=np.diag([3.,1,-2])
Am,Bm=Q1@L@Q1.T,Q2@L@Q2.T; Om=Q2@Q1.T
chk('L4.16 (c)',np.allclose(Om@Am@Om.T,Bm) and np.allclose(Om.T@Om,np.eye(3)))
cases=[([[3,1],[1,3]],(8,6)),([[1,2],[2,1]],(-3,2)),([[-1,0],[0,-2]],(2,-3)),([[1,1],[1,1]],(0,2))]
ok2=all(np.isclose(np.linalg.det(A(M,float)),d) and np.isclose(np.trace(A(M,float)),t) for M,d,t in [(M,dt[0],dt[1]) for M,dt in cases])
ok2&=np.allclose(np.linalg.eigvalsh(A([[1,1],[1,1.]])),[0,2]) and np.allclose(A([[1,1],[1,1.]])@A([1,-1]),0)
for _ in range(200):
    M=rng.normal(size=(2,2)); M=M+M.T; w=np.linalg.eigvalsh(M)
    ok2&=((w>0).all())==(np.linalg.det(M)>0 and np.trace(M)>0)
ok2&=np.isclose(np.linalg.det(np.diag([-1,-1,4.])),4) and np.trace(np.diag([-1,-1,4.]))==2
chk('L4.17',ok2)
print('ALL OK' if ok else 'SOME FAILED')
