"""Numbers printed in Module L5 (la-schur) and in the original items of old Module 1 placed there, recomputed."""
import numpy as np, cmath, math
ok=True
def chk(name,cond):
    global ok
    cond=bool(cond)
    if not cond: ok=False
    print(('ok  ' if cond else 'FAIL'),name)
A=np.array
rng=np.random.default_rng(5)
def eig(M): return np.sort_complex(np.linalg.eigvals(A(M,complex)))
def close(a,b,t=1e-9):
    """Same multiset of complex numbers, matched by nearness (sorting is unstable for equal real parts)."""
    a=list(A(a,complex).ravel()); b=list(A(b,complex).ravel())
    if len(a)!=len(b): return False
    for x in b:
        k=int(np.argmin([abs(x-y) for y in a]))
        if abs(x-a[k])>t*max(1,abs(x)): return False
        a.pop(k)
    return True
# Session 1
chk('S1 opening: (-i)^3 = i',(-1j)**3==1j)
z,w=3+4j,1-2j
chk('L5.1',z+w==4+2j and z*w==11-2j and z.conjugate()==3-4j and abs(z)==5 and np.isclose(1/z,(3-4j)/25) and np.isclose(z/w,-1+2j) and np.isclose(abs(z*w),5*np.sqrt(5)))
ok2=True
for _ in range(100):
    a,b=rng.normal(size=2); ok2&=np.isclose(cmath.exp(1j*a)*cmath.exp(1j*b),cmath.exp(1j*(a+b)))
    s,ph,k=abs(rng.normal())+.1,rng.normal(),int(rng.integers(1,7)); roots=[s**(1/k)*cmath.exp(1j*(ph+2*math.pi*j)/k) for j in range(k)]
    ok2&=all(np.isclose(r**k,s*cmath.exp(1j*ph)) for r in roots) and len({(round(r.real,9),round(r.imag,9)) for r in roots})==k
chk('Proposition L5.3 on random numbers',ok2)
cr=[cmath.exp(1j*math.pi/6),cmath.exp(5j*math.pi/6),cmath.exp(3j*math.pi/2)]
chk('Worked example: cube roots of i',all(np.isclose(r**3,1j) for r in cr) and np.isclose(sum(cr),0) and np.isclose(cr[0],np.sqrt(3)/2+.5j) and np.isclose(cr[1],-np.sqrt(3)/2+.5j) and np.isclose(cr[2],-1j)
    and close(np.roots([1,0,0,-1]),[1,-.5+np.sqrt(3)/2*1j,-.5-np.sqrt(3)/2*1j]))
chk('S1 figure points',np.allclose([120+80*math.cos(math.pi/6),115-80*math.sin(math.pi/6)],[189.3,75],atol=.05))
chk('S1 retrieval',np.isclose((1+1j)**8,16) and close(np.roots([1,-2,2]),[1+1j,1-1j]))
chk('L5.2',close(np.roots([1,0,0,0,-1]),[1,1j,-1,-1j]) and all(np.isclose(sum(cmath.exp(2j*math.pi*k/n) for k in range(n)),0) for n in range(2,12)))
chk('L5.3',[t**3-3*t+1 for t in (-2,0,1,2)]==[-1,1,-1,3] and np.all(np.isreal(np.roots([1,0,-3,1]))))
th=rng.normal(); G=A([[math.cos(th),-math.sin(th)],[math.sin(th),math.cos(th)]])
chk('L5.4',np.allclose(np.poly(G),[1,-2*math.cos(th),1]) and close(np.linalg.eigvals(G),[cmath.exp(1j*th),cmath.exp(-1j*th)]))
ok2=True
for _ in range(30):                     # the minimizer of |p| is a root: check |p| at the roots and that the bound grows
    n=int(rng.integers(1,6)); c=rng.normal(size=n+1)+1j*rng.normal(size=n+1); r=np.roots(c)
    ok2&=all(abs(np.polyval(c,x))<1e-8*max(1,np.abs(c).sum()*max(1,abs(x))**n) for x in r) and len(r)==n
    Z=10*np.max(np.abs(c))/abs(c[0])+1; ok2&=abs(np.polyval(c,Z))>abs(c[-1]) or n==0
chk('Theorem L5.4 on random polynomials',ok2)
# Session 2
v=A([1,1j])
chk('S2 opening',v@v==0 and np.isclose(np.vdot(v,v),2))
ok2=True
for _ in range(20):                     # Gram-Schmidt with conjugates gives a unitary matrix
    M=rng.normal(size=(4,4))+1j*rng.normal(size=(4,4)); Q=[]
    for a in M.T:
        r=a-sum(np.vdot(q,a)*q for q in Q); Q.append(r/np.linalg.norm(r))
    U=A(Q).T; ok2&=np.allclose(U.conj().T@U,np.eye(4)) and np.allclose(U@U.conj().T,np.eye(4))
chk('Lemma L5.7 part 5',ok2)
chk('S2 second question',close(np.linalg.eigvals(A([[1,1j],[1j,1]])),[1+1j,1-1j]))
chk('S2 retrieval',np.isclose(np.vdot(A([1+1j,2]),A([1+1j,2])),6) and np.isclose(np.vdot(A([1j,1]),A([1+1j,2])),3-1j) and np.isclose(np.vdot(A([1j,1]),A([1,1j])),0))
chk('Example 1.2',close(np.linalg.eigvals([[2,1],[1,2]]),[3,1]) and np.allclose(A([[0,-1],[1,0]])@A([1,-1j]),1j*A([1,-1j])) and np.allclose(A([[0,-1],[1,0]])@A([1,1j]),-1j*A([1,1j])))
chk('Drills 1.9 to 1.12',close(np.linalg.eigvals([[2,1],[0,3]]),[2,3]) and np.allclose(A([[2,1],[0,3]])@A([1,1]),[3,3]) and close(np.linalg.eigvals([[0,1],[-2,3]]),[1,2])
    and close(np.linalg.eigvals([[4,1],[2,3]]),[5,2]) and np.allclose(A([[4,1],[2,3]])@A([1,-2]),[2,-4]) and close(np.linalg.eigvals([[1,2],[3,2]]),[4,-1]))
chk('Drills 1.14, 1.16 and 1.8',close(np.linalg.eigvals([[2,0,0],[1,3,0],[4,5,1]]),[2,3,1]) and np.isclose(np.linalg.det(A([[2,0,0],[1,3,0],[4,5,1.]])),6)
    and close(np.linalg.eigvals([[.8,.2],[.4,.6]]),[1,.4]))
Am=A([[1,-2],[1,3]]); vv=A([-1+1j,1])
chk('L5.5',np.allclose(np.poly(Am),[1,-4,5]) and np.allclose(Am@vv,(2+1j)*vv) and np.allclose(Am@vv.conj(),(2-1j)*vv.conj()) and np.isclose(np.vdot(vv,vv.conj()),1+2j))
U=A([[1,1],[1j,-1j]])/np.sqrt(2)
chk('L5.6',np.allclose(U.conj().T@U,np.eye(2)) and np.allclose(U@A([1,1]),A([2,0])/np.sqrt(2)) and all(np.isclose(np.linalg.norm(U@x),np.linalg.norm(x)) for x in rng.normal(size=(5,2))+1j*rng.normal(size=(5,2))))
# Session 3
A5=A([[3,1],[-1,1.]]); u1=A([1,-1])/np.sqrt(2); w5=A([1,1])/np.sqrt(2); U5=np.c_[u1,w5]
chk('Example 1.5',np.allclose(np.poly(A5),[1,-4,4]) and np.allclose(U5.T@A5@U5,[[2,2],[0,2]]) and np.allclose(A5@w5,A([4,0])/np.sqrt(2)))
chk('S3 opening',np.linalg.matrix_rank(A5-2*np.eye(2))==1)
ok2=True
for _ in range(30):                     # Schur form, Corollary 1.6 and Cayley-Hamilton on random complex matrices
    n=int(rng.integers(1,6)); M=rng.normal(size=(n,n))+1j*rng.normal(size=(n,n)); lam=np.linalg.eigvals(M)
    ok2&=np.isclose(np.trace(M),lam.sum()) and np.isclose(np.linalg.det(M),np.prod(lam))
    c=np.poly(M); P=sum(ci*np.linalg.matrix_power(M,n-k) for k,ci in enumerate(c)); ok2&=np.allclose(P,0,atol=1e-8*max(1,np.abs(M).max()**n))
    q=[1,-2,3]; ok2&=close(np.linalg.eigvals(M@M-2*M+3*np.eye(n)),lam**2-2*lam+3,1e-7)
chk('Corollary 1.6 and Problem L5.8 on random matrices',ok2)
N=A([[0,1],[0,0.]]); e=1e-4
chk('Example 1.7',np.allclose(N@N,0) and close(np.linalg.eigvals([[0,1],[e,0]]),[np.sqrt(e),-np.sqrt(e)]))
chk('Quick check after Example 1.7',np.isclose(sum([1,1/2,1/3]),11/6) and [t*t-t for t in (1,2,3)]==[0,2,6])
chk('S3 retrieval',np.isclose(1j*(-1j),1) and np.allclose(A([[0,-1],[1,0]])@A([[0,-1],[1,0]]),-np.eye(2)))
chk('Drills 1.13 and 1.15',np.allclose(np.poly([[5,4],[-1,1]]),[1,-6,9]) and np.linalg.matrix_rank(A([[2,4],[-1,-2]]))==1 and np.allclose(A([[5,4],[-1,1]])@A([2,-1]),[6,-3])
    and 4+1==5 and 8-1==7 and (4+1)*(1+1)==10)
A7=A([[4,1],[2,3.]]); U7=np.c_[A([1,1])/np.sqrt(2),A([1,-1])/np.sqrt(2)]
chk('L5.7',np.allclose(U7.T@A7@U7,[[5,1],[0,2]]))
W=A([[.5,10],[0,.5]])
chk('L5.9',all(np.allclose(np.linalg.matrix_power(W,k),[[.5**k,k*.5**(k-1)*10],[0,.5**k]]) for k in range(1,30)) and np.isclose(np.linalg.norm(W@A([0,1])),np.sqrt(100.25))
    and np.isclose(np.linalg.norm(W@W@A([0,1])),np.sqrt(100+1/16)) and abs(np.sqrt(100.25)-10.01)<5e-3 and abs(np.sqrt(100.0625)-10.003)<5e-4
    and all(k/2**(k-1)<=2*k/((k-1)*(k-2))+1e-12 for k in range(3,60)) and np.allclose(np.linalg.matrix_power(W,200),0))
# Session 4
ok2=True
for _ in range(30):                     # Theorem 1.9 and Proposition L5.8
    n=int(rng.integers(1,6)); Q=np.linalg.qr(rng.normal(size=(n,n))+1j*rng.normal(size=(n,n)))[0]; L=np.diag(rng.normal(size=n)+1j*rng.normal(size=n))
    Nm=Q@L@Q.conj().T; ok2&=np.allclose(Nm.conj().T@Nm,Nm@Nm.conj().T)
    H=rng.normal(size=(n,n))+1j*rng.normal(size=(n,n)); H=H+H.conj().T; ok2&=np.allclose(np.linalg.eigvals(H).imag,0,atol=1e-9)
    K=H*1j; ok2&=np.allclose(np.linalg.eigvals(K).real,0,atol=1e-9)
    ok2&=np.allclose(np.abs(np.linalg.eigvals(Q)),1)
    x=rng.normal(size=n)+1j*rng.normal(size=n); k=int(rng.integers(1,6)); m=np.abs(np.diag(L)).max()
    ok2&=np.linalg.norm(np.linalg.matrix_power(Nm,k)@x)<=m**k*np.linalg.norm(x)*(1+1e-9)
chk('Theorem 1.9, Proposition L5.8 and Problem L5.10 (a) on random matrices',ok2)
chk('S4 opening',np.isclose(np.vdot(A([1,-1j]),A([1,1j])),0))
chk('S4 retrieval and quick check',close(np.linalg.eigvals([[0,2],[-2,0]]),[2j,-2j]) and not np.allclose(A([[1,1],[0,1]])@A([[1,0],[1,1]]),A([[1,0],[1,1]])@A([[1,1],[0,1]])))
chk('Drills 1.18 and 1.22',np.allclose(A([[1,1],[0,1]])@A([[1,0],[1,1]]),[[2,1],[1,1]]) and np.allclose(A([[1,0],[1,1]])@A([[1,1],[0,1]]),[[1,1],[1,2]])
    and close(np.linalg.eigvals([[0,-1],[1,0]]),[1j,-1j]))
A11=A([[4,1],[2,3.]])
chk('Problem 1.1',close(np.linalg.eigvals(A11),[5,2]) and close(np.linalg.eigvals(A11@A11-3*A11),[10,-2]) and close(np.linalg.eigvals(np.linalg.inv(A11)),[.2,.5]) and A([1,1])@A([1,-2])==-1)
A8=A([[1,-1],[1,1.]]); U8=A([[1,1],[-1j,1j]])/np.sqrt(2)
chk('Problem 1.8',np.allclose(A8.T@A8,2*np.eye(2)) and np.allclose(A8@A8.T,2*np.eye(2)) and np.allclose(U8.conj().T@A8@U8,np.diag([1+1j,1-1j])) and np.allclose(U8.conj().T@U8,np.eye(2)))
ok2=True
for _ in range(50):
    Q=np.linalg.qr(rng.normal(size=(3,3)))[0]
    if np.linalg.det(Q)<0: Q[:,0]*=-1
    ok2&=np.min(np.abs(np.linalg.eigvals(Q)-1))<1e-9
chk('L5.10 (b) on random rotations',ok2)
print('ALL OK' if ok else 'SOME FAILED')
