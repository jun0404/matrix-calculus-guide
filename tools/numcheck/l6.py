"""Numbers printed in Module L6 (la-svd) and in the original items of old Module 1 placed there, recomputed."""
import numpy as np
ok=True
def chk(name,cond):
    global ok
    cond=bool(cond)
    if not cond: ok=False
    print(('ok  ' if cond else 'FAIL'),name)
A=np.array
rng=np.random.default_rng(6)
sv=lambda M:np.linalg.svd(A(M,float),compute_uv=False)
s2,s3,s5,s6=np.sqrt(2),np.sqrt(3),np.sqrt(5),np.sqrt(6)
# Session 1
A1=A([[2,2],[-1,1.]])
t=np.linspace(0,2*np.pi,400); P=A1@np.vstack([np.cos(t),np.sin(t)])
chk('S1 opening: the image is x^2/8 + y^2/2 = 1',np.allclose(np.poly(A1),[1,-3,4]) and np.allclose(P[0]**2/8+P[1]**2/2,1) and np.allclose(A1@A([1,1])/s2,[2*s2,0]) and np.allclose(A1@A([1,-1])/s2,[0,-s2]))
chk('S1 figure points',np.allclose([150+35/s2,120-35/s2],[174.7,95.3],atol=.05) and np.allclose([150+35*2*s2,120+35*s2],[249,169.5],atol=.05))
U,S,Vt=np.linalg.svd(A1)
chk('Example 1.19',np.allclose(S,[2*s2,s2]) and np.allclose(A1.T@A1,[[5,3],[3,5]]) and np.isclose(S.prod(),4) and np.isclose((S**2).sum(),10) and np.allclose(np.abs(np.linalg.eigvals(A1)),2)
    and np.allclose(2*s2*np.outer([1,0],A([1,1])/s2)+s2*np.outer([0,-1],A([1,-1])/s2),A1))
chk('S1 retrieval',all(np.allclose(np.sort(sv(M))[::-1][:min(M.shape)],np.sqrt(np.clip(np.sort(np.linalg.eigvalsh(M@M.T))[::-1][:min(M.shape)],0,None))) for M in rng.normal(size=(5,2,4))))
chk('Drills 1.33 to 1.37 and map Drill 1.5',np.allclose(sv([[0,2],[0,0]]),[2,0]) and np.allclose(sv([[1,1],[1,-1]]),[s2,s2]) and np.allclose(sv([[3,0],[4,5]]),[3*s5,s5])
    and np.allclose(sv([[1,2],[2,4]]),[5,0]) and np.allclose(sv(np.diag([3,-2])),[3,2]) and np.isclose(3*s5*s5,15))
chk('Problem 1.4',np.allclose(sv(np.diag([3,-4])),[4,3]) and np.allclose(4*np.outer([0,-1],[0,1])+3*np.outer([1,0],[1,0]),np.diag([3,-4])) and np.allclose(2*np.outer([1,0],[0,1]),[[0,2],[0,0]]))
T=A([[1,1],[1,0],[0,1.]]); u1=A([2,1,1])/s6; u2=A([0,1,-1])/s2; u3=A([1,-1,-1])/s3; v1=A([1,1])/s2; v2=A([1,-1])/s2
chk('L6.1',np.allclose(sv(T),[s3,1]) and np.allclose(T@v1,s3*u1) and np.allclose(T@v2,u2) and np.isclose(u3@u1,0) and np.isclose(u3@u2,0) and np.allclose(s3*np.outer(u1,v1)+np.outer(u2,v2),T) and np.allclose(T.T@u3,0))
ok2=True
for _ in range(20):
    M=rng.normal(size=(3,4)); Q=np.linalg.qr(rng.normal(size=(3,3)))[0]; R=np.linalg.qr(rng.normal(size=(4,4)))[0]
    ok2&=np.allclose(sv(M),sv(M.T)) and np.allclose(sv(Q@M@R),sv(M))
chk('L6.2',ok2 and np.isclose(sv(np.diag([1,0.])@np.diag([0,1.]))[0],0))
# Session 2
B=A([[3,0],[4,5.]])
chk('S2 opening',np.isclose(sv(B)[0],3*s5) and abs(3*s5-6.71)<5e-3 and np.isclose(np.linalg.norm(B[1]),np.sqrt(41)) and np.isclose(np.linalg.norm(B),np.sqrt(50)) and sv(B)[0]>np.sqrt(41))
ok2=True
for _ in range(20):
    M=rng.normal(size=(5,3))@rng.normal(size=(3,4)); b=rng.normal(size=5)
    ok2&=np.allclose(np.linalg.pinv(M)@b,np.linalg.lstsq(M,b,rcond=None)[0]) and np.linalg.matrix_rank(M)==3 and np.isclose(np.linalg.norm(M,2),sv(M)[0]) and np.isclose(np.linalg.norm(M)**2,(sv(M)**2).sum())
chk('Theorem 1.20 on random matrices',ok2)
Qr=np.linalg.qr(rng.normal(size=(4,4)))[0]
chk('Quick check (orthogonal)',np.allclose(sv(Qr),1) and np.isclose(np.linalg.norm(Qr),2))
X=A([[2,2],[-2,-2],[1,-1],[-1,1.]]); y=A([1,-3,2,0.])
chk('Example 1.21',np.allclose(X.T@X,[[10,6],[6,10]]) and np.allclose(sv(X),[4,2]) and np.allclose(np.linalg.lstsq(X,y,rcond=None)[0],[1,0]) and np.allclose(X.T@y,[10,6]) and np.allclose(y-X@A([1,0]),[-1,-1,1,1])
    and np.allclose(X@A([1,1])/s2,[2*s2,-2*s2,0,0]))
chk('S2 retrieval',abs(np.sqrt(100+1+1e-4)-10.05)<5e-3)
chk('Drills 1.38 and 1.39',np.allclose(sv([[1,1,0],[0,0,1]]),[s2,1]) and np.allclose(A([[1,1,0],[0,0,1.]])@A([1,-1,0]),0) and np.isclose(sv(A([[1],[2],[2.]]))[0],3))
ok2=True
for _ in range(20):
    M=rng.normal(size=(3,3)); N=rng.normal(size=(3,3)); x=rng.normal(size=3)
    ok2&=sv(M@N)[0]<=sv(M)[0]*sv(N)[0]+1e-12 and np.linalg.norm(M@x)>=sv(M)[-1]*np.linalg.norm(x)-1e-12
chk('L6.3',ok2 and np.isclose(sv([[1,1],[1,1]])[0],2))
al=4.; w=np.linalg.solve(X.T@X+al*np.eye(2),X.T@y)
chk('L6.4',np.allclose(w,[.65,.15]) and np.isclose(4/(16+al),1/5) and np.isclose(2/(4+al),1/4) and np.linalg.norm(w)<1)
chk('Problem 1.11',all(np.allclose(sv(np.outer(u,v))[0],np.linalg.norm(u)*np.linalg.norm(v)) and np.allclose(np.linalg.pinv(np.outer(u,v)),np.outer(v,u)/(u@u*(v@v))) for u,v in [(rng.normal(size=3),rng.normal(size=4)) for _ in range(5)]))
# Session 3
W=A([[3,1,2],[1,3,2.]]); W1=2*np.ones((2,3))
U,S,Vt=np.linalg.svd(W)
chk('Example 1.23',np.allclose(S,[2*s6,2]) and np.allclose(W@W.T,[[14,10],[10,14]]) and np.allclose(S[0]*np.outer(U[:,0],Vt[0]),W1) and np.isclose(np.linalg.norm(W@A([1,0,0])-W1@A([1,0,0])),s2)
    and np.isclose(np.linalg.norm((W-W1)@A([1,-1,0])/s2),2))
ok2=True
for _ in range(30):                     # no random matrix of rank k beats the truncated SVD
    M=rng.normal(size=(4,5)); k=int(rng.integers(1,4)); U,S,Vt=np.linalg.svd(M); Mk=(U[:,:k]*S[:k])@Vt[:k]
    Bk=rng.normal(size=(4,k))@rng.normal(size=(k,5))
    ok2&=np.isclose(np.linalg.norm(M-Mk,2),S[k]) and np.isclose(np.linalg.norm(M-Mk),np.sqrt((S[k:]**2).sum())) and np.linalg.norm(M-Bk,2)>=S[k]-1e-12 and np.linalg.norm(M-Bk)>=np.sqrt((S[k:]**2).sum())-1e-12
chk('Theorem 1.22 on random matrices',ok2)
H=np.block([[np.zeros((2,2)),A1],[A1.T,np.zeros((2,2))]])
chk('Checks: dilation, Eckart-Young, stability',np.allclose(np.sort(np.linalg.eigvalsh(H)),[-2*s2,-s2,s2,2*s2]) and np.isclose(sv(A1-A([[2,2],[0,0]]))[0],s2)
    and abs(sv(A1+A([[.1,0],[0,0]]))[0]-2.900)<5e-4 and abs(sv(A1+A([[.1,0],[0,0]]))[1]-1.4137)<5e-5
    and abs(sv(A1+A([[.1,0],[0,0]]))[0]-2*s2-.072)<5e-4 and abs(s2-sv(A1+A([[.1,0],[0,0]]))[1]-.0006)<5e-5)
chk('S3 retrieval',abs(np.sqrt(1.25)-1.118)<5e-4 and abs(np.sqrt(35.25)-5.94)<5e-3)
chk('Drill 1.40 and map Drill 1.2',np.isclose(sv(np.diag([0,2,1.]))[0],2) and np.isclose(np.sqrt(5),np.linalg.norm(np.diag([0,2,1.]))) and np.allclose(np.sort(np.linalg.eigvalsh([[0,3],[3,0]])),[-3,3]))
chk('Problem 1.12',np.allclose(sv(B),[3*s5,s5]) and np.allclose(np.linalg.svd(B)[1][0]*np.outer(np.linalg.svd(B)[0][:,0],np.linalg.svd(B)[2][0]),1.5*A([[1,1],[3,3]])))
ok2=True
for _ in range(20):
    M=rng.normal(size=(3,3)); U,S,Vt=np.linalg.svd(M); Bn=M-S[2]*np.outer(U[:,2],Vt[2])
    ok2&=abs(np.linalg.det(Bn))<1e-9 and np.isclose(np.linalg.norm(M-Bn,2),S[2])
chk('L6.5',ok2 and np.isclose(sv(np.diag([1,1e-3]))[-1],1e-3) and np.isclose(np.linalg.det(1e-3*np.eye(2)),1e-6) and np.isclose(sv(1e-3*np.eye(2))[-1],1e-3))
# Session 4
ok2=True
for _ in range(40):                     # Ky Fan, Fan, Hoffman-Wielandt on random symmetric matrices
    n=4; Ma=rng.normal(size=(n,n)); Ma=Ma+Ma.T; Mb=rng.normal(size=(n,n)); Mb=Mb+Mb.T
    la=np.sort(np.linalg.eigvalsh(Ma))[::-1]; lb=np.sort(np.linalg.eigvalsh(Mb))[::-1]
    V=np.linalg.qr(rng.normal(size=(n,2)))[0]
    ok2&=np.trace(V.T@Ma@V)<=la[:2].sum()+1e-9 and np.trace(Ma@Mb)<=la@lb+1e-9 and ((la-lb)**2).sum()<=np.linalg.norm(Ma-Mb)**2+1e-9 and np.trace(Ma@Mb)>=la@lb[::-1]-1e-9
chk('Theorems 1.24, 1.25, Corollary 1.26 on random matrices',ok2)
Q=A([[0,1],[1,0.]])
chk('S4 opening',np.isclose(np.trace(np.diag([4,1.])@np.diag([1,3.])),7) and np.isclose(np.trace(np.diag([4,1.])@Q@np.diag([1,3.])@Q.T),13))
chk('Text after Ky Fan and Fan',np.isclose(np.trace(np.diag([2,1.])@np.diag([1,3.])),5) and 2*3+1*1==7)
Ad=A([[2,1],[1,2.]])
chk('Checks: aligned and not aligned, Hoffman-Wielandt and Lidskii',np.isclose(np.trace(Ad@np.diag([2,0.])),4) and np.isclose(np.trace(Ad@np.ones((2,2))),6)
    and np.allclose(np.sort(np.linalg.eigvalsh(Ad+np.diag([.3,-.1])))[::-1]-[3,1],[.1198,.0802],atol=5e-5) and abs(.1198**2+.0802**2-.0208)<5e-4)
chk('S4 retrieval',8==5+3 and 4==3+1)
chk('Drills 1.41 to 1.47',np.isclose(np.trace(np.diag([3,1.])@np.diag([1,2.])),5) and 5<=9 and 4+2==6 and 3*5+1*2==17 and 3*2+1*5==11
    and np.allclose(np.sort(np.linalg.eigvalsh([[2,.2],[.2,1]]))[::-1],[2.0385,.9615],atol=5e-5) and abs(2*.0385**2-.0030)<1e-4 and np.isclose(np.linalg.norm(np.diag([2,1.])-A([[2,.2],[.2,1]]))**2,.08))
ok2=True
for _ in range(20):
    Ma=rng.normal(size=(4,4)); Ma=Ma+Ma.T; la=np.sort(np.linalg.eigvalsh(Ma))[::-1]; d=np.sort(np.diag(Ma))[::-1]
    ok2&=all(d[:k].sum()<=la[:k].sum()+1e-9 for k in range(1,5)) and la[-1]-1e-9<=d.min() and d.max()<=la[0]+1e-9
    Pm=rng.normal(size=(4,4)); Pm=Pm@Pm.T; ok2&=np.trace(Ma@Pm)<=la[0]*np.trace(Pm)+1e-9
chk('Problem 1.9 and the bound for positive semidefinite B',ok2)
print('ALL OK' if ok else 'SOME FAILED')
