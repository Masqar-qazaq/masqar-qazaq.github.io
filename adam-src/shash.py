# мех, бороды, усы, чубы — прядями; картинка прядей
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from pisir import *
def tufts(W=512,H=512,seed=3):
    """сверху четыре пучка меха, снизу четыре пряди бороды; яркость и прозрачность"""
    k=4;rng=np.random.default_rng(seed);A=np.zeros((H,W),np.float32);L=np.full((H,W),.5,np.float32);w,h=W//4,H//2
    for q in range(8):
        a=np.zeros((h*k,w*k),np.float32);l=np.full((h*k,w*k),.42,np.float32);beard=q>=4;n=230 if not beard else 170;C=rng.random((14,3))
        for i in range(n):
            c=C[rng.integers(0,14)];x0=.5+(rng.random()-.5)*.92
            if beard:x1=x0+(c[0]*.7+.15-x0)*.45+(rng.random()-.5)*.06;t1=.55+.44*rng.random()**.8;t1=min(t1,.99-.5*abs(x0-.5)**1.5)
            else:x1=x0+(c[0]*.9+.05-x0)*.30+(rng.random()-.5)*.10;t1=(.45+.5*rng.random())*(1-.55*abs(2*x0-1)**2.5)
            t=np.linspace(0,t1,22);x=x0+(x1-x0)*t**1.4+(.018 if beard else .010)*np.sin(t*(6+7*c[1])+c[2]*6)*t;pts=np.c_[x*w*k,t*h*k].astype(np.float32);b=float(np.clip(.50+.24*(c[1]-.5)+rng.normal()*.13,.10,.98));th0=k*(1.15+.7*rng.random())
            for j in range(21):
                s=j/21;th=max(1,int(round(th0*(1-.75*s**2))));f=b*(.55+.45*min(1.,t[j]*4))*(1+.35*s);p0=tuple(int(v) for v in pts[j]);p1=tuple(int(v) for v in pts[j+1]);cv2.line(l,p0,p1,min(1.,f),th,cv2.LINE_AA);cv2.line(a,p0,p1,1.,th,cv2.LINE_AA)
        a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);l=cv2.resize(l,(w,h),interpolation=cv2.INTER_AREA);y,x=q//4*h,q%4*w;A[y:y+h,x:x+w]=a;L[y:y+h,x:x+w]=l
    m=A>.35;i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);return L[i[0],i[1]],np.clip(A*1.12,0,1)
def ribbons(P,W0,W1,tile,across,out,cols=1,arch=.0,rng=None,u0=0.,u1=1.):
    """P: (сколько, точек, 3); возвращает V, U, T, доля длины, нормаль наружу"""
    m,n,_=P.shape;V=[];U=[];T=[];Q=[];O=[];o=0;t=np.linspace(0,1,n)
    for i in range(m):
        d=np.gradient(P[i],axis=0);d/=np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None];a=across[i]-(d*across[i]).sum(-1)[:,None]*d;a/=np.maximum(np.linalg.norm(a,axis=1),1e-6)[:,None];w=W0[i]+(W1[i]-W0[i])*t;f=rng.random()<.5 if rng is not None else 0;row=tile[i]//4;col=tile[i]%4
        for k in range(cols+1):
            x=k/cols-.5;V.append(P[i]+a*(w*x)[:,None]-out[i]*(arch*(2*x)**2));uu=(k/cols if not f else 1-k/cols);U.append(np.c_[np.full(n,(col+.02+.96*uu)/4),(row+u0+(u1-u0)*(.004+.992*t))/2]);Q.append(t);O.append(np.broadcast_to(out[i],(n,3)) if np.ndim(out[i])==1 else out[i])
        for k in range(cols):
            for j in range(n-1):A_=o+k*n+j;T+=[[A_,A_+n,A_+1],[A_+1,A_+n,A_+n+1]]
        o+=(cols+1)*n
    return np.vstack(V),np.vstack(U),np.array(T),np.hstack(Q),np.vstack(O)
def fur(R,N,D,L,w,rng,seg=3,lift=.45,droop=.0,tile0=0,spread_=.25):
    """мех: R корни, N наружу, D куда зачёсан, L длина"""
    m=len(R);t=np.linspace(0,1,seg);L=np.broadcast_to(L,(m,))*(.75+.5*rng.random(m));d=N*lift+D*(1-lift)+rng.normal(0,spread_,(m,3))*.35;d/=np.linalg.norm(d,axis=1)[:,None];P=R[:,None]+d[:,None]*(L[:,None]*t)[:,:,None];P[:,:,1]-=droop*(L[:,None]*t**2);P=P-N[:,None]*.002;ac=np.cross(d,N);bad=np.linalg.norm(ac,axis=1)<1e-3;ac[bad]=np.cross(d[bad],[0,1.,0]);return ribbons(P,np.broadcast_to(w,(m,))*(.8+.4*rng.random(m)),np.broadcast_to(w,(m,))*1.05,tile0+rng.integers(0,4,m),ac,N,rng=rng)
if __name__=='__main__':
    l,a=tufts();cv2.imwrite('/tmp/tufts.png',(np.hstack([l,a,l*a])*255).astype(np.uint8))
