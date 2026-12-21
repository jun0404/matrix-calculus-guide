"""Numbers printed in Module L2 (la-ls) and in the original items placed there, recomputed."""
from fractions import Fraction as F
import numpy as np
ok=True
def chk(name,cond):
    global ok
    if not cond: ok=False
    print(('ok  ' if cond else 'FAIL'),name)
A=np.array
def lsq(X,y): return np.linalg.lstsq(A(X,float),A(y,float),rcond=None)[0]
# Session 1
X=A([[1,0],[1,1],[1,2.]]); y=A([0,3,3.])
w=lsq(X,y); r=y-X@w
chk('S1 opening line',np.allclose(w,[.5,1.5]) and np.allclose(r,[-.5,1,-.5]) and np.isclose(r@r,1.5))
chk('S1 lines through two points',np.isclose((3-1.5)**2,2.25) and (3-6)**2==9 and (0-3)**2==9)
chk('S1 normal equations',np.allclose(X.T@X,[[3,3],[3,5]]) and np.allclose(X.T@y,[6,9]) and np.allclose(X.T@r,0))
chk('S1 Pythagoras',np.isclose(y@y,18) and np.isclose((X@w)@(X@w),16.5))
Xc=A([[1,1,0],[1,1,0],[1,0,1],[1,0,1.]]); yc=A([1,3,4,6.])
chk('S1 rank-deficient',np.allclose(Xc.T@Xc,[[4,2,2],[2,2,0],[2,0,2]]) and np.allclose(Xc.T@yc,[14,4,10]) and all(np.allclose(Xc.T@Xc@A([c,2-c,5-c]),[14,4,10]) and np.allclose(Xc@A([c,2-c,5-c]),[2,2,5,5]) for c in (0,1,7/3,3.5)))
x1=A([1,2,3.]); y1=A([1,2,4.]); b=x1@y1/(x1@x1); r1=y1-b*x1
chk('Drill 40.1 and L2.1(c)',np.isclose(b,17/14) and np.allclose(np.round(r1,3),[-.214,-.429,.357]) and np.isclose(r1@x1,0) and np.isclose(r1.sum(),-2/7))
w3=lsq([[1,0],[1,1],[1,2]],[1,3,4]); r3=A([1,3,4.])-A([[1,0],[1,1],[1,2.]])@w3
chk('Drill 40.3 and 40.7',np.allclose(w3,[7/6,1.5]) and np.allclose(r3,[-1/6,1/3,-1/6]) and np.isclose(r3.sum(),0) and np.isclose(A([0,1,2.])@r3,0))
Xr=A([[1,0],[1,2],[0,1.]]); yr=A([2,2,0.]); wr=A([1,1.])
chk('Problem 0.8 (c)',np.isclose(np.sum((Xr@wr-yr)**2)/3,1) and np.allclose(Xr.T@Xr,[[2,2],[2,5]]) and np.allclose(Xr.T@yr,[4,4]) and np.isclose(wr@(Xr.T@Xr/3)@wr-2*(Xr.T@yr/3)@wr+yr@yr/3,1))
# Session 2
x5=A([0,1,2,3,10.]); y5=A([1,2,2,4,9.]); X5=np.c_[np.ones(5),x5]
H=X5@np.linalg.inv(X5.T@X5)@X5.T
w5=lsq(X5,y5); y5b=y5.copy(); y5b[4]=10; w5b=lsq(X5,y5b)
chk('S2 opening',np.isclose((X5@w5b-X5@w5)[4],H[4,4]) and abs(H[4,4]-0.936)<5e-4 and abs(H[0,4]+0.146)<5e-4 and np.isclose((X5@w5b-X5@w5)[0],H[0,4]))
chk('S2 leverages',np.allclose(np.round(np.diag(H),3),[.363,.277,.223,.201,.936]) and np.isclose(np.trace(H),2) and np.isclose(np.sum((x5-3.2)**2),62.8))
chk('S2 figure lines',np.allclose(np.round(w5,4),[1.0318,.8025]) and np.allclose(np.round(w5b,4),[.8854,.9108]))
chk('L2.7',np.allclose(np.round(H[:,4],3),[-.146,-.038,.070,.178,.936]) and abs(3.2-0.2/(6.8/62.8)-1.35)<0.01 and abs(6.8/62.8-.108)<5e-4)
H3=X@np.linalg.inv(X.T@X)@X.T
chk('L2.4',np.allclose(H3,A([[5,2,-1],[2,2,2],[-1,2,5.]])/6) and np.allclose(H3@y,[.5,2,3.5]))
J=np.ones((5,5))/5; Q=H-J
chk('L2.5',np.allclose(H@J,J) and np.allclose(Q@Q,Q) and np.all(np.diag(H)>=0.2-1e-12))
chk('L2.6(c)',np.allclose(lsq(X,[0,1,2]),[0,1]))
M=np.eye(5)-H; chk('L2.8',np.allclose(M@X5,0) and np.isclose(np.trace(M),3))
chk('Drill 40.4 and 40.5',np.allclose(np.ones((3,3))/3@np.ones(3),1) and np.allclose(x1**2/(x1@x1),A([1,4,9])/14))
# Session 3
d=1e-8; XL=A([[1,1],[d,0],[0,d]]); yL=A([2,d,d])
G=XL.T@XL
singular=False
try:
    wn=np.linalg.solve(G,XL.T@yL); singular=not np.all(np.isfinite(wn)) or not np.allclose(wn,[1,1],atol=1e-3)
except np.linalg.LinAlgError: singular=True
Qd,Rd=np.linalg.qr(XL); wq=np.linalg.solve(Rd,Qd.T@yL)
chk('S3 Laeuchli',G[0,0]==1.0 and singular and np.max(np.abs(wq-1))<1e-12)
print('     QR error',np.max(np.abs(wq-1)))
Qx,Rx=np.linalg.qr(X); s=np.sign(np.diag(Rx)); Rx=(Rx.T*s).T
chk('S3 example QR',np.allclose(Rx,[[3**.5,3**.5],[0,2**.5]]) and np.allclose(np.linalg.solve(Rx,(Qx*s).T@y),[.5,1.5]))
X9=A([[1,1],[1,-1],[1,3.]]); y9=A([1,2,3.]); Q9,R9=np.linalg.qr(X9); s9=np.sign(np.diag(R9)); R9=(R9.T*s9).T
chk('L2.9',np.allclose(R9,[[3**.5,3**.5],[0,2*2**.5]]) and np.allclose(lsq(X9,y9),[7/4,1/4]) and np.allclose(X9.T@X9,[[3,3],[3,11]]) and np.allclose(X9.T@y9,[6,8]))
chk('S3 pseudoinverse example',np.allclose(np.linalg.pinv(Xc)@yc,[7/3,-1/3,8/3]))
chk('S3 retrieval',np.isclose(np.linalg.pinv(A([[3],[4.]]))@A([1,2.]),0.44))
chk('Drills 40.29 40.31 40.35 40.34',np.allclose(np.linalg.pinv(A([[1,1.]]))@[2],[1,1]) and np.allclose(np.linalg.pinv(A([[2,1.]]))@[5],[2,1]) and np.allclose(np.linalg.pinv(A([[1,1.]])),[[.5],[.5]]) and np.allclose(np.linalg.pinv(A([[1,0.]]))@[1],[1,0]) and np.isclose(np.linalg.norm(A([1,0])-A([1,1])),1))
u=A([1,2.]); v=A([1,1.]); Xu=np.outer(u,v)
chk('L2.11',np.allclose(np.linalg.pinv(Xu),np.outer(v,u)/((u@u)*(v@v))) and np.allclose(np.linalg.pinv(Xu)@[1,2],[.5,.5]))
Am=A([[1,1.]]); Bm=A([[1],[0.]])
chk('L2.12',np.isclose(np.linalg.pinv(Am@Bm)[0,0],1) and np.isclose((np.linalg.pinv(Bm)@np.linalg.pinv(Am))[0,0],.5))
v13=np.linalg.pinv(A([[1,10.]]))@[2]
chk('L2.13',np.allclose(np.linalg.pinv(A([[1,1.]]))@[2],[1,1]) and np.allclose(v13*[1,10],[2/101,200/101]))
# Session 4
def ridge(X,y,l): return np.linalg.solve(X.T@X+l*np.eye(X.shape[1]),X.T@y)
chk('S4 lambda 1',np.allclose(ridge(Xc,yc,1),[2,0,2]) and np.allclose(Xc@ridge(Xc,yc,1),[2,2,4,4]))
chk('S4 formulas',all(np.allclose(ridge(Xc,yc,l),[14/(l+6),(4*l-4)/((l+6)*(l+2)),(10*l+32)/((l+6)*(l+2))]) for l in (.01,.5,1,3)))
chk('S4 limit',np.allclose(ridge(Xc,yc,1e-9),[7/3,-1/3,8/3],atol=1e-6))
D=lambda l:3*(l+6)*(l+2)
chk('L2.17',all(np.allclose(ridge(Xc,yc,l)-A([7/3,-1/3,8/3]),l/D(l)*A([-7*(l+2),l+20,-8*l-34])) and np.linalg.norm(ridge(Xc,yc,l)-A([7/3,-1/3,8/3]))<=2*l for l in (1e-3,.1,.5,1)) and np.sqrt(441+441+1764)<52)
chk('Drill 40.8 and 40.10',np.isclose((x1@y1)/(x1@x1+1),17/15) and np.isclose((17/3)/(14/3+1/3),17/15))
chk('L2.14',np.isclose((x1@y1)/(x1@x1+14),17/28))
chk('L2.15',all(np.linalg.norm(ridge(Xc,yc,l))<=np.linalg.norm(A([7/3,-1/3,8/3]))+1e-12 and np.sum((Xc@ridge(Xc,yc,l)-yc)**2)>=np.sum((Xc@A([7/3,-1/3,8/3])-yc)**2)-1e-12 for l in (.1,1,10)))
chk('L2.16',21-F(289,13)==F(-16,13) and F(17,13)*13==17)
chk('L2.18',np.isclose((17+14)/(14+14),31/28) and np.isclose((17/14+1)/2,31/28))
print('ALL OK' if ok else 'SOME FAILED')
