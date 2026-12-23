"""Numbers printed in Module L1 (la-sys), recomputed with exact fractions and numpy."""
from fractions import Fraction as F
import numpy as np
ok=True
def chk(name,cond):
    global ok
    if not cond: ok=False
    print(('ok  ' if cond else 'FAIL'),name)
def rref(M):
    A=[[F(x) for x in r] for r in M]; m=len(A); n=len(A[0]); r=0; piv=[]
    for c in range(n):
        k=next((i for i in range(r,m) if A[i][c]!=0),None)
        if k is None: continue
        A[r],A[k]=A[k],A[r]; p=A[r][c]; A[r]=[x/p for x in A[r]]
        for i in range(m):
            if i!=r and A[i][c]!=0:
                f=A[i][c]; A[i]=[a-f*b for a,b in zip(A[i],A[r])]
        piv.append(c); r+=1
        if r==m: break
    return A,piv
def mat(M): return np.array(M,dtype=float)
def eq(a,b): return np.allclose(mat(a),mat(b))
A0=[[1,2,1],[2,4,3],[3,6,4]]
R,p=rref([r+[b] for r,b in zip(A0,[4,9,13])])
chk('S1 opening rref',R==[[1,2,0,3],[0,0,1,1],[0,0,0,0]] and p==[0,2])
chk('S1 opening family',all(eq(mat(A0)@np.array([3-2*t,t,1.0]),[4,9,13]) for t in (-2,0,1.5)))
R,p=rref([r+[b] for r,b in zip(A0,[4,9,14])]); chk('S1 right side 14 inconsistent',p==[0,2,3])
chk('S1 retrieval',all(np.allclose(mat([[1,0,-1],[0,1,3]])@np.array([2+t,-1-3*t,t]),[2,-1]) for t in (0,1,-2)))
R,p=rref([[1,2,-1,1,2],[2,4,-1,3,7]]); chk('L1.1 rref',R==[[1,2,0,2,5],[0,0,1,1,3]])
chk('L1.1 family',all(np.allclose(mat([[1,2,-1,1],[2,4,-1,3]])@(np.array([5,0,3,0])+s*np.array([-2,1,0,0])+t*np.array([-2,0,-1,1])),[2,7]) for s,t in ((0,0),(1,1),(2,-3))))
E=mat([[1,0,0],[-2,1,0],[0,0,1]]); Er=mat([[1,0,0],[2,1,0],[0,0,1]]); S=mat([[0,0,1],[0,1,0],[1,0,0]])
chk('L1.2',np.allclose(E@Er,np.eye(3)) and np.allclose(S@S,np.eye(3)) and np.allclose(E@mat([[1,2],[2,5],[0,1]]),[[1,2],[0,1],[0,1]]))
A3=[[1,2,0,1],[2,4,1,4],[3,6,1,5]]
R,p=rref(A3); chk('L1.3 rref',R==[[1,2,0,1],[0,0,1,2],[0,0,0,0]] and p==[0,2])
a=mat(A3).T; chk('L1.3 relations',np.allclose(a[1],2*a[0]) and np.allclose(a[3],a[0]+2*a[2]))
X5=[[1,1,0],[1,1,0],[1,0,1],[1,0,1]]; y5=[2,2,5,5]
R,p=rref([r+[b] for r,b in zip(X5,y5)])
chk('L1.5 rref',R[:2]==[[1,0,1,5],[0,1,-1,-3]] and np.linalg.matrix_rank(mat(X5))==2)
chk('L1.5 family and predictions',all(np.allclose(mat(X5)@np.array([5-t,-3+t,t]),y5) for t in (0,1,7)))
chk('L1.5 drop columns',np.allclose(np.linalg.lstsq(mat(X5)[:,:2],y5,rcond=None)[0],[5,-3]) and np.allclose(np.linalg.lstsq(mat(X5)[:,1:],y5,rcond=None)[0],[2,5]))
X=mat([[1,0,1,0,1],[0,1,1,0,0],[0,0,0,1,1]]); y=np.array([2,1,1.]); s3=np.array([-1,-1,1,0,0.]); s5=np.array([-1,0,0,-1,1.]); wp=np.array([2,1,0,1,0.])
chk('S2 opening',np.allclose(X@wp,y) and np.allclose(X@s3,0) and np.allclose(X@s5,0) and np.linalg.matrix_rank(X)==3)
chk('L1.6',np.allclose(mat(A3)@[-2,1,0,0],0) and np.allclose(mat(A3)@[-1,0,-2,1],0))
N=mat([[0,1],[0,0]]); chk('L1.8',np.allclose(N@N,0))
z=np.ones(5); chk('L1.10a',z@wp==4 and z@(wp+s3)==3 and all(np.isclose(z@(wp+s*s3+t*s5),4-s-t) for s,t in ((1,2),(-1,0.5))))
z2=np.array([1,1,2,0,1.]); chk('L1.10c',z2@s3==0 and z2@s5==0 and z2@wp==3 and np.allclose(z2,X[0]+X[1]))
T=[0,1,1,2]; Xc=mat([[1,t,t*t,t**3] for t in T])
chk('L1.11',np.linalg.matrix_rank(Xc)==3 and np.allclose(Xc@[0,2,-3,1],0) and np.allclose(Xc@[1,0,1,0],[1,2,2,5]) and all(np.isclose(np.polyval([c,1-3*c,2*c,1],3),10+6*c) for c in (-1,0,2)))
A=mat([[1,0],[0,1],[1,1]]); B1=mat([[1,0,0],[0,1,0]]); B2=mat([[0,-1,1],[0,1,0]])
chk('S3 opening',np.allclose(B1@A,np.eye(2)) and np.allclose(B2@A,np.eye(2)))
Ai=mat([[2,1,1],[1,1,0],[1,0,2]]); chk('S3 example',np.allclose(np.linalg.inv(Ai),[[2,-2,-1],[-2,3,1],[-1,1,1]]))
R,p=rref([r+e for r,e in zip([[2,1,1],[1,1,0],[1,0,2]],[[1,0,0],[0,1,0],[0,0,1]])])
chk('S3 example steps',[row[3:] for row in R]==[[2,-2,-1],[-2,3,1],[-1,1,1]])
chk('L1.12a',np.allclose(np.linalg.inv(mat([[1,2,0],[2,5,1],[0,1,2]])),[[9,-4,2],[-4,2,-1],[2,-1,1]]))
Bs=[[1,2,0],[2,5,1],[0,1,1]]; R,p=rref(Bs)
chk('L1.12b',R[:2]==[[1,0,-2],[0,1,1]] and np.allclose(mat(Bs)@[2,-1,1],0))
L=np.linalg.inv(A.T@A)@A.T
chk('L1.13',np.allclose(L,mat([[2,-1,1],[-1,2,1]])/3) and all(np.allclose(mat([[1-s,-s,s],[-t,1-t,t]])@A,np.eye(2)) for s,t in ((0,0),(1/3,1/3),(2,-5))) and all(np.isclose(r[0]+r[1],r[2]) for r in L))
Al=mat([[2,1,1],[4,3,3],[2,3,4]]); Lm=mat([[1,0,0],[2,1,0],[1,2,1]]); U=mat([[2,1,1],[0,1,1],[0,0,1]])
chk('L1.15',np.allclose(Lm@U,Al) and np.allclose(np.linalg.solve(Al,[4,10,9]),[1,1,1]) and np.allclose(np.linalg.solve(Al,[2,4,2]),[1,0,0]) and np.allclose(np.linalg.solve(Lm,[4,10,9]),[4,2,1]))
a1=mat([[1,0]]); b1=mat([[1],[0]]); chk('L1.16',np.allclose(a1@b1,[[1]]) and np.allclose(b1@a1,[[1,0],[0,0]]))
Ee=mat([[1,1,0]]); D=mat([[.5],[.5],[0]]); DE=D@Ee
chk('L1.17',np.allclose(DE@[1,1,0],[1,1,0]) and np.allclose(DE@[1,0,0],[.5,.5,0]) and np.linalg.matrix_rank(DE)==1)
yc=np.array([1,1,-1.]); chk('S4 opening certificate',np.allclose(mat(A0).T@yc,0) and yc@[4,9,14]==-1)
Q,_=np.linalg.qr(mat(A0)[:,[0,2]]); b=np.array([4,9,14.]); res=b-Q@Q.T@b
chk('S4 projection certificate is a multiple of (1,1,-1)',np.allclose(np.cross(res,yc),0) and res@b>0)
Aw=mat([[1,0,1],[0,1,1]]); bw=np.array([1,2.])
xp=np.linalg.pinv(Aw)@bw
chk('S4 example',np.allclose(xp,[0,1,1]) and np.allclose(Aw@[1,1,-1],0) and all(np.isclose(np.sum(np.array([1+t,2+t,-t])**2),3*(t+1)**2+2) for t in (-3,0,2)) and np.allclose(Aw.T@np.linalg.solve(Aw@Aw.T,bw),[0,1,1]))
Ar=mat([[1,2,1],[2,4,3]]); chk('L1.18',np.linalg.matrix_rank(Ar)==2 and np.allclose(Ar@[-2,1,0],0))
aa=np.array([1,2,2.]); zz=np.array([3,0,0.])
chk('L1.19',np.allclose(np.linalg.pinv(aa[None,:])@[9],[1,2,2]) and np.allclose(zz+np.linalg.pinv(aa[None,:])@[9-aa@zz],[11/3,4/3,4/3]) and np.isclose(np.linalg.norm(np.array([2/3,4/3,4/3])),2))
Af=mat([[1,1],[2,2]]); chk('L1.21',np.linalg.matrix_rank(Af@Af.T)==1 and np.allclose(np.linalg.pinv(Af)@[1,2],[.5,.5]))
Xg=mat([[1,2]]); yg=np.array([5.])
def gd(w0,steps):
    w=np.array(w0,float); out=[w.copy()]
    for _ in range(steps):
        w=w-0.1*Xg.T@(Xg@w-yg); out.append(w.copy())
    return out
W=gd([0,0],200); W2=gd([1,0],200)
chk('L1.22',np.allclose(W[1],[.5,1]) and np.allclose(W[2],[.75,1.5]) and np.allclose(W[-1],[1,2]) and np.allclose(W2[-1],[1.8,1.6]))
print('ALL OK' if ok else 'SOME FAILED')
