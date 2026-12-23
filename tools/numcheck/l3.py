"""Numbers printed in Module L3 (la-sym) and in the original items placed there, recomputed."""
from fractions import Fraction as F
import numpy as np
ok=True
def chk(name,cond):
    global ok
    cond=bool(cond)
    if not cond: ok=False
    print(('ok  ' if cond else 'FAIL'),name)
A=np.array
def R(M,x):
    M=A(M,float); x=A(x,float); return x@M@x/(x@x)
def eig(M):
    w,V=np.linalg.eigh(A(M,float)); return w[::-1],V[:,::-1]
def iseig(M,v,lam):
    v=A(v,float); return np.allclose(A(M,float)@v,lam*v)
rng=np.random.default_rng(1)
s2,s3=np.sqrt(2),np.sqrt(3)
# Session 1
A2=A([[2,1],[1,2.]])
th=np.linspace(0,np.pi,721)
vals=[R(A2,[np.cos(t),np.sin(t)]) for t in th]
chk('S1 worked example: 2+sin 2theta',np.allclose(vals,2+np.sin(2*th)) and np.isclose(max(vals),3) and np.isclose(min(vals),1)
    and np.isclose(th[int(np.argmax(vals))],np.pi/4) and np.isclose(th[int(np.argmin(vals))],3*np.pi/4))
chk('S1 opening: eigenvectors of A',iseig(A2,[1,1],3) and iseig(A2,[1,-1],1) and np.allclose(A2@A([1,0.]),[2,1]))
S=A([[1,1],[0,1.]]); T=A([[0,-1],[1,0.]])
chk('S1 shear and quarter turn',np.allclose((S+S.T)/2,[[1,.5],[.5,1]]) and np.allclose(eig((S+S.T)/2)[0],[1.5,.5]) and iseig((S+S.T)/2,[1,1],1.5)
    and np.allclose(S@A([1,1.]),[2,1]) and all(abs(x@T@x)<1e-12 for x in rng.normal(size=(20,2))))
chk('S1 retrieval numbers (diag(5,2))',np.isclose(R(np.diag([5,2]),[1,0]),5) and np.isclose(R(np.diag([5,2]),[0,1]),2))
chk('Drill 1.1',np.isclose(R(np.diag([4,1]),[1,1]),2.5) and np.isclose(R(np.diag([4,1]),[2,1]),3.4))
chk('Drill 1.3',np.isclose(R(np.diag([3,1]),[1,0]),3) and np.isclose(R(np.diag([3,1]),[1,1]),2) and np.isclose(R(np.diag([3,1]),[1,2]),1.4))
P=A([[1,1],[1,1.]])/2; Fl=A([[0,1],[1,0.]])
chk('L3.1',iseig(np.diag([2,3]),[1,0],2) and iseig(np.diag([2,3]),[0,1],3) and iseig(P,[1,1],1) and iseig(P,[1,-1],0) and iseig(Fl,[1,1],1) and iseig(Fl,[1,-1],-1))
B=A([[3,2],[2,0.]])
vals=[R(B,[np.cos(t),np.sin(t)]) for t in th]
chk('L3.2',np.allclose(vals,1.5+1.5*np.cos(2*th)+2*np.sin(2*th)) and np.isclose(max(vals),4) and np.isclose(min(vals),-1)
    and np.isclose(np.sqrt(9/4+4),2.5) and iseig(B,[2,1],4) and iseig(B,[-1,2],-1) and np.isclose(np.tan(np.arctan2(.8,.6)/2),.5))
N=A([[1,1],[0,2.]])
chk('L3.4',iseig(N,[1,0],1) and iseig(N,[1,1],2) and A([1,0])@A([1,1])==1 and np.allclose(N@A([0,1.]),[1,2]))
xs=[A([1,0.])]
for k in range(3): xs.append(A2@xs[-1])
chk('L3.5',np.allclose(xs[1:],[[2,1],[5,4],[14,13]]) and np.isclose(R(A2,xs[1]),2.8) and abs(R(A2,xs[2])-2.976)<5e-4 and abs(R(A2,xs[3])-2.997)<5e-4
    and np.isclose(R(A2,xs[2]),122/41) and np.isclose(R(A2,xs[3]),1094/365)
    and all(np.allclose(np.linalg.matrix_power(A2,k)@A([1,0.]),[(3**k+1)/2,(3**k-1)/2]) for k in range(12)))
# Session 2
c=np.cos(np.pi/4)
chk('S2 figure points',np.allclose([150+30*c,130-30*c],[171.2,108.8],atol=.05) and np.allclose([150+90*c,130-90*c],[213.6,66.4],atol=.05))
img=A2@A([1,0.]); q1=A([1,1])/s2; q2=A([1,-1])/s2
chk('S2 image of (1,0) on the ellipse',np.isclose((img@q1/3)**2+(img@q2)**2,1))
ok2=True
for _ in range(200):
    a,b,d=rng.normal(size=3); M=A([[a,b],[b,d]]); S_,P_=a+d,a*d-b*b; D=S_*S_-4*P_
    r=np.sort([(S_+np.sqrt(D))/2,(S_-np.sqrt(D))/2]); ok2&=D>=0 and np.allclose(r,np.sort(np.linalg.eigvalsh(M)))
chk('Lemma L3.6 on random symmetric matrices',ok2)
ok2=True
for _ in range(200):
    p,q,r_,s=rng.normal(size=4)*(rng.random(4)<.7); M=A([[p,q],[r_,s]])
    if abs(p*s-q*r_)<1e-9 and np.any(M!=0):
        v=[x for x in (A([s,-r_]),A([q,-p])) if np.any(x!=0)]
        ok2&=len(v)>0 and np.allclose(M@v[0],0)
    if abs(p*s-q*r_)>1e-9:
        ok2&=np.allclose(M@(A([[s,-q],[-r_,p]])/(p*s-q*r_)),np.eye(2))
for M in (A([[1,2],[2,4.]]),A([[0,1],[0,0.]]),A([[0,0],[1,0.]])):
    p,q,r_,s=M.ravel(); v=[x for x in (A([s,-r_]),A([q,-p])) if np.any(x!=0)]; ok2&=np.allclose(M@v[0],0)
chk('Lemma L3.6 null vector and inverse',ok2)
Mr=A([[13,6],[6,22.]])/5
chk('S2 retrieval',iseig(Mr,[1,2],5) and iseig(Mr,[2,-1],2) and np.isclose(np.trace(Mr),7))
J=np.ones((3,3))
bases=[[A([1,1,1])/s3,A([1,-1,0])/s2,A([1,1,-2])/np.sqrt(6)],[A([1,1,1])/s3,A([1,0,-1])/s2,A([1,-2,1])/np.sqrt(6)]]
chk('L3.6',np.allclose(eig(J)[0],[3,0,0]) and all(np.allclose(np.array(Bs)@np.array(Bs).T,np.eye(3)) and iseig(J,Bs[0],3) and iseig(J,Bs[1],0) and iseig(J,Bs[2],0) for Bs in bases)
    and np.allclose(J/3@J/3,J/3))
P2=A([[1,1],[0,0.]])
chk('L3.7',np.allclose(P2@P2,P2) and iseig(P2,[1,0],1) and iseig(P2,[1,-1],0) and A([1,0])@A([1,-1])!=0)
G=A([[3,1],[1,3.]]); bb=A([4,4.])
def gd(eta,n=400):
    w=A([5,3.])          # the error (4,2) has parts along both eigenvectors
    for _ in range(n): w=w-eta*(G@w-bb)
    return w
chk('L3.8',np.allclose(G@A([1,1.]),bb) and np.allclose(eig(G)[0],[4,2]) and np.isclose(abs(1-4/3),1/3) and np.isclose(abs(1-2/3),1/3)
    and np.allclose(gd(.49),[1,1]) and np.allclose(gd(1/3,60),[1,1]) and np.linalg.norm(gd(.51,200))>1e3 and np.isclose((2-1)/(2+1),1/3) and np.isclose((10-1)/(10+1),9/11))
chk('Drill 1.17',iseig([[1,2],[2,1]],[1,1],3) and iseig([[1,2],[2,1]],[1,-1],-1))
chk('Drill 1.19',iseig(G,[1,1],4) and iseig(G,[1,-1],2) and np.allclose(4*np.outer(q1,q1)+2*np.outer(q2,q2),G))
chk('Drill 1.20',iseig([[4,2],[2,1]],[2,1],5) and iseig([[4,2],[2,1]],[1,-2],0) and np.allclose(np.outer([2,1],[2,1]),[[4,2],[2,1]]))
x=A([3,1.]); cc=A([x@q1,x@q2])
chk('Drill 1.23',np.allclose(cc,[4/s2,2/s2]) and np.isclose(4*cc[0]**2+2*cc[1]**2,36) and np.allclose(G@x,[10,6]) and np.isclose(x@G@x,36))
chk('Drill 1.24',np.allclose(eig([[2,0,0],[0,1,1],[0,1,1]])[0],[2,2,0]) and iseig([[2,0,0],[0,1,1],[0,1,1]],[0,1,-1],0) and iseig([[2,0,0],[0,1,1],[0,1,1]],[0,1,1],2))
chk('Drill 1.4',np.allclose(np.roots([1,-7,10]),[5,2]))
chk('Drill 1.27',np.allclose(eig([[5,2],[2,2]])[0],[6,1]) and iseig([[5,2],[2,2]],[2,1],6) and iseig([[5,2],[2,2]],[1,-2],1) and np.allclose(np.roots([1,-7,6]),[6,1]))
chk('Example 1.10',np.allclose(np.linalg.matrix_power(A2,5),[[122,121],[121,122]]) and np.allclose(np.linalg.inv(A2),A([[2,-1],[-1,2]])/3)
    and np.allclose(1.5*np.ones((2,2))+.5*A([[1,-1],[-1,1]]),A2))
# Session 3
A10=np.linalg.matrix_power(A2.astype(np.int64),10)
Be=A([[s2,1],[1,s2]])
chk('S3 opening',A10[0,0]==29525 and A10[0,1]==29524 and (3**10+1)//2==29525 and np.allclose(Be@Be,[[3,2*s2],[2*s2,3]]))
H=(A([[s3+1,s3-1],[s3-1,s3+1]]))/2
chk('S3 square root of A',np.allclose(H@H,A2) and np.allclose(H,s3*np.outer(q1,q1)+np.outer(q2,q2)))
Q=np.c_[q1,q2]
def fA(f,M=A2):
    w,V=np.linalg.eigh(M); return V@np.diag(f(w))@V.T
ok2=True
for _ in range(50):
    M=rng.normal(size=(4,4)); M=M+M.T; w,V=np.linalg.eigh(M)
    f=np.exp; g=lambda t:t**3-2*t
    ok2&=np.allclose(fA(f,M)@fA(g,M),fA(lambda t:f(t)*g(t),M)) and np.isclose(np.trace(fA(f,M)),np.sum(np.exp(w))) and np.allclose(fA(g,M),M@M@M-2*M)
    xx=rng.normal(size=4); ok2&=np.isclose(xx@fA(f,M)@xx,np.sum(np.exp(w)*(V.T@xx)**2))
# independence of the eigenbasis for a repeated eigenvalue
M=np.diag([2.,2,5]); U=np.linalg.qr(rng.normal(size=(2,2)))[0]; V2=np.eye(3); V2[:2,:2]=U
ok2&=np.allclose(V2@np.diag(np.cbrt([2,2,5]))@V2.T,np.diag(np.cbrt([2,2,5])))
chk('Proposition L3.8 on random matrices',ok2)
Mr=A([[2.5,1.5],[1.5,2.5]])
chk('S3 retrieval',np.allclose(eig(Mr)[0],[4,1]) and np.allclose(Mr@Mr-5*Mr+4*np.eye(2),0) and np.allclose(eig(np.linalg.inv(Mr))[0],[1,.25]) and np.allclose(eig(fA(np.sqrt,Mr))[0],[2,1]))
x=A([2,1.]); cw=A([x@q1,x@q2]); wts=cw**2/(cw@cw)
sq=fA(np.sqrt)
chk('Check: one vector, three functions',np.allclose(wts,[.9,.1]) and np.isclose(3*.9+.1,2.8) and np.isclose(R(A2,x),2.8) and np.isclose(.9/3+.1,.4)
    and np.isclose(R(np.linalg.inv(A2),x),.4) and np.isclose(x@np.linalg.inv(A2)@x,2) and abs(.9*s3+.1-1.659)<5e-4 and np.isclose(R(sq,x),.9*s3+.1))
Tri=A([[2,1,0],[1,2,1],[0,1,2.]])
chk('Check: diagonal entry, tridiagonal eigenvalues',np.allclose(eig(Tri)[0],[2+s2,2,2-s2]) and abs(2-s2-0.586)<5e-4 and abs(2+s2-3.414)<5e-4)
chk('Drill 1.21',np.allclose(np.linalg.inv(G),A([[3,-1],[-1,3]])/8) and np.allclose(fA(np.sqrt,G),A([[2+s2,2-s2],[2-s2,2+s2]])/2))
chk('Drill 1.32',np.isclose(A([1,.9])@A2@A([1,.9]),5.42) and np.isclose(A([1,.9])@A([1,.9]),1.81) and abs(R(A2,[1,.9])-2.9945)<5e-5)
chk('Drill 1.7',np.allclose(eig([[4,np.sqrt(6)],[np.sqrt(6),3]])[0],[6,1]) and np.allclose(eig([[3.5,2.5],[2.5,3.5]])[0],[6,1]) and 7>6)
B3=A([[1,2],[2,1.]])
chk('Problem 1.3',np.isclose(R(B3,[1,0]),1) and np.isclose(R(B3,[1,1]),3) and np.isclose(R(B3,[1,-1]),-1) and np.isclose(R(B3,[2,1]),13/5)
    and np.allclose(1.5*np.ones((2,2))-.5*A([[1,-1],[-1,1]]),B3))
chk('Problem 1.26',np.isclose(np.trace(np.linalg.matrix_power(A2,3)),28) and np.isclose(np.sum(A2*A2),10) and np.isclose(np.sum(A2*(A2@A2)),28))
A5=A([[5,4],[4,5.]]); Xw=A([[2,2],[1,0],[0,1.]]); Ais=fA(lambda t:1/np.sqrt(t),A5); Z=Xw@Ais
chk('L3.9',np.allclose(eig(A5)[0],[9,1]) and np.allclose(fA(np.sqrt,A5),A2) and np.allclose(Ais,A([[2,-1],[-1,2]])/3) and np.allclose(B3@B3,A5)
    and np.allclose(eig(B3)[0],[3,-1]) and np.allclose(Xw.T@Xw,A5) and np.allclose(Z,A([[2,2],[2,-1],[-1,2]])/3) and np.allclose(Z.T@Z,np.eye(2))
    and np.allclose(A([[np.sqrt(5),2],[2,np.sqrt(5)]])@A([[np.sqrt(5),2],[2,np.sqrt(5)]]),[[9,4*np.sqrt(5)],[4*np.sqrt(5),9]]))
# Session 4
D3=np.diag([3.,2,1])
ab=np.linspace(0,2*np.pi,721); vv=[R(D3,np.cos(t)*A([1,0,0])+np.sin(t)*A([0,1,1])/s2) for t in ab]
chk('Example 1.14',np.isclose(min(vv),1.5) and np.isclose(min(R(D3,[np.cos(t),np.sin(t),0]) for t in ab),2) and np.isclose(min(R(D3,[np.cos(t),0,np.sin(t)]) for t in ab),1))
chk('Check: two subspaces with the same worst case',all(np.isclose(R(D3,[a,b,a]),2) for a,b in rng.normal(size=(20,2))))
E=A([[0,.1],[.1,0]])
chk('Quick check after Weyl',np.allclose(eig(np.diag([2,1.])+E)[0],[(3+np.sqrt(1.04))/2,(3-np.sqrt(1.04))/2]) and abs((3+np.sqrt(1.04))/2-2.0099)<5e-5 and abs((3-np.sqrt(1.04))/2-0.9901)<5e-5)
ev=eig(A2+np.diag([.3,-.1]))[0]
chk('Check: Weyl',abs(ev[0]-3.1198)<5e-5 and abs(ev[1]-1.0802)<5e-5 and -.1<=ev[0]-3<=.3 and -.1<=ev[1]-1<=.3)
chk('Example 1.17 and interlacing can touch',np.allclose(eig(Tri[:2,:2])[0],[3,1]) and np.allclose(Tri[np.ix_([0,2],[0,2])],2*np.eye(2))
    and iseig(Tri,[1,s2,1],2+s2) and iseig(Tri,[1,0,-1],2) and iseig(Tri,[1,-s2,1],2-s2))
chk('S4 figure positions',np.allclose(100+52.5*A([2-s2,2,2+s2,1,3]),[130.8,205,279.2,152.5,257.5],atol=.05))
chk('Drill 1.26 and 1.31',np.isclose(min(R(D3,[np.cos(t),np.sin(t),0]) for t in ab),2) and np.isclose(min(R(np.diag([4,3,1.]),[np.cos(t),0,np.sin(t)]) for t in ab),1))
chk('Drill 1.29',np.allclose(eig([[2,.2],[.2,1]])[0],[1.5+np.sqrt(.29),1.5-np.sqrt(.29)]) and abs(1.5+np.sqrt(.29)-2.0385)<5e-5 and abs(1.5-np.sqrt(.29)-0.9615)<5e-5)
ok2=True
for _ in range(300):
    Qr=np.linalg.qr(rng.normal(size=(3,3)))[0]; Am=Qr@np.diag([5,3,1.])@Qr.T
    Bm=Am[1:,1:]; lb=eig(Bm)[0]; ok2&=5+1e-9>=lb[0]>=3-1e-9 and 3+1e-9>=lb[1]>=1-1e-9
    Er=rng.normal(size=(3,3)); Er=Er+Er.T; Er*=.5/np.max(abs(np.linalg.eigvalsh(Er)))
    ok2&=2.5-1e-9<=eig(Am+Er)[0][1]<=3.5+1e-9
chk('S4 retrieval on random matrices',ok2)
Xf=A([[1,0,0],[1,1,0],[0,1,1],[0,0,1.]]); Gf=Xf.T@Xf
ok2=np.allclose(Gf,Tri) and np.isclose((2+s2)/(2-s2),3+2*s2) and abs(3+2*s2-5.83)<5e-3 and np.allclose(eig(Gf[:2,:2])[0],[3,1])
for _ in range(300):
    Xr_=rng.normal(size=(6,4)); Gr=Xr_.T@Xr_; k=lambda M:(lambda w:w[0]/w[-1])(eig(M)[0])
    for j in range(4):
        keep=[i for i in range(4) if i!=j]; Bm=Gr[np.ix_(keep,keep)]
        ok2&=np.allclose(Bm,Xr_[:,keep].T@Xr_[:,keep]) and k(Bm)<=k(Gr)*(1+1e-9)
chk('L3.10',ok2)
ok2=np.allclose(eig(np.diag([2,0.])+np.diag([-1,3.]))[0],[3,1]) and min(np.linalg.eigvalsh(np.diag([-1,3.])))==-1
for _ in range(300):
    Am=rng.normal(size=(4,4)); Am=Am+Am.T; Em=rng.normal(size=(4,3)); Em=Em@Em.T; cst=rng.normal()
    ok2&=np.all(eig(Am+Em)[0]>=eig(Am)[0]-1e-9) and np.allclose(eig(Am+cst*np.eye(4))[0],eig(Am)[0]+cst)
    l1,ln=sorted(rng.random(2)*5+.01)[::-1]; al=rng.random()*3; ok2&=(l1+al)/(ln+al)<=l1/ln+1e-12
chk('L3.11 and the ridge remark',ok2)
ok2=True
for _ in range(300):
    Am=rng.normal(size=(5,5)); Am=Am+Am.T; Em=rng.normal(size=(5,5)); Em=(Em+Em.T)/10
    la,le,lae=eig(Am)[0],eig(Em)[0],eig(Am+Em)[0]
    ok2&=np.all(la+le[-1]-1e-9<=lae) and np.all(lae<=la+le[0]+1e-9)
    W=np.linalg.qr(rng.normal(size=(5,3)))[0]; lb=eig(W.T@Am@W)[0]
    ok2&=all(la[k]+1e-9>=lb[k]>=la[k+2]-1e-9 for k in range(3))
chk('Theorems 1.15 and 1.16 on random matrices',ok2)
print('ALL OK' if ok else 'SOME FAILED')
