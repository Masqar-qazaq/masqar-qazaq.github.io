# лучи по сеткам: дерево коробок на numba. Tree(V,T).ray(O,D,tmax) -> t, треугольник, u, v ; .occ — просто «закрыто ли»; .near — ближайшая точка
import numpy as np
from numba import njit,prange
@njit(cache=True)
def _build(C,lo,hi,leaf=4):
    n=len(C);idx=np.arange(n);cap=2*n+2;L=np.full(cap,-1,np.int64);R=np.full(cap,-1,np.int64);S=np.zeros(cap,np.int64);E=np.zeros(cap,np.int64);BL=np.zeros((cap,3));BH=np.zeros((cap,3));cnt=1;st=[(0,0,n)]
    while st:
        k,a,b=st.pop();S[k]=a;E[k]=b
        for d in range(3):
            mn=1e18;mx=-1e18
            for i in range(a,b):
                j=idx[i]
                if lo[j,d]<mn:mn=lo[j,d]
                if hi[j,d]>mx:mx=hi[j,d]
            BL[k,d]=mn;BH[k,d]=mx
        if b-a<=leaf:continue
        ax=0;w=-1.
        for d in range(3):
            mn=1e18;mx=-1e18
            for i in range(a,b):
                q=C[idx[i],d]
                if q<mn:mn=q
                if q>mx:mx=q
            if mx-mn>w:w=mx-mn;ax=d;mid=(mn+mx)/2
        i=a;j=b-1
        while i<=j:
            if C[idx[i],ax]<mid:i+=1
            else:
                t=idx[i];idx[i]=idx[j];idx[j]=t;j-=1
        if i==a or i==b:
            q=np.argsort(C[idx[a:b],ax]);idx[a:b]=idx[a:b][q];i=(a+b)//2
        l=cnt;r=cnt+1;cnt+=2;L[k]=l;R[k]=r;st.append((l,a,i));st.append((r,i,b))
    return idx,L[:cnt],R[:cnt],S[:cnt],E[:cnt],BL[:cnt],BH[:cnt]
@njit(cache=True,fastmath=True)
def _hit(o,d,tmax,P0,E1,E2,idx,L,R,S,E,BL,BH,anyhit):
    iv0=1/d[0] if abs(d[0])>1e-12 else 1e12;iv1=1/d[1] if abs(d[1])>1e-12 else 1e12;iv2=1/d[2] if abs(d[2])>1e-12 else 1e12;st=np.empty(96,np.int64);sp=1;st[0]=0;bt=tmax;bi=-1;bu=0.;bv=0.
    while sp:
        sp-=1;k=st[sp];a=(BL[k,0]-o[0])*iv0;b=(BH[k,0]-o[0])*iv0;t0=min(a,b);t1=max(a,b);a=(BL[k,1]-o[1])*iv1;b=(BH[k,1]-o[1])*iv1;t0=max(t0,min(a,b));t1=min(t1,max(a,b));a=(BL[k,2]-o[2])*iv2;b=(BH[k,2]-o[2])*iv2;t0=max(t0,min(a,b));t1=min(t1,max(a,b))
        if t1<max(t0,0.) or t0>bt:continue
        if L[k]>=0:st[sp]=L[k];st[sp+1]=R[k];sp+=2;continue
        for q in range(S[k],E[k]):
            i=idx[q];e1=E1[i];e2=E2[i];p0=d[1]*e2[2]-d[2]*e2[1];p1=d[2]*e2[0]-d[0]*e2[2];p2=d[0]*e2[1]-d[1]*e2[0];det=e1[0]*p0+e1[1]*p1+e1[2]*p2
            if abs(det)<1e-16:continue
            f=1/det;s0=o[0]-P0[i,0];s1=o[1]-P0[i,1];s2=o[2]-P0[i,2];u=f*(s0*p0+s1*p1+s2*p2)
            if u<-1e-6 or u>1+1e-6:continue
            q0=s1*e1[2]-s2*e1[1];q1=s2*e1[0]-s0*e1[2];q2=s0*e1[1]-s1*e1[0];v=f*(d[0]*q0+d[1]*q1+d[2]*q2)
            if v<-1e-6 or u+v>1+1e-6:continue
            t=f*(e2[0]*q0+e2[1]*q1+e2[2]*q2)
            if t>1e-7 and t<bt:
                bt=t;bi=i;bu=u;bv=v
                if anyhit:return bt,bi,bu,bv
    return bt,bi,bu,bv
@njit(parallel=True,cache=True)
def _rays(O,D,tm,P0,E1,E2,idx,L,R,S,E,BL,BH,anyhit):
    n=len(O);t=np.zeros(n);i_=np.zeros(n,np.int64);u=np.zeros(n);v=np.zeros(n)
    for k in prange(n):t[k],i_[k],u[k],v[k]=_hit(O[k],D[k],tm[k],P0,E1,E2,idx,L,R,S,E,BL,BH,anyhit)
    return t,i_,u,v
@njit(cache=True,fastmath=True)
def _tri(p,a,ab,ac):
    # ближайшая точка треугольника (Ericson)
    ap=p-a;d1=ab@ap;d2=ac@ap
    if d1<=0 and d2<=0:return 0.,0.
    b=a+ab;bp=p-b;d3=ab@bp;d4=ac@bp
    if d3>=0 and d4<=d3:return 1.,0.
    vc=d1*d4-d3*d2
    if vc<=0 and d1>=0 and d3<=0:return d1/(d1-d3),0.
    c=a+ac;cp=p-c;d5=ab@cp;d6=ac@cp
    if d6>=0 and d5<=d6:return 0.,1.
    vb=d5*d2-d1*d6
    if vb<=0 and d2>=0 and d6<=0:return 0.,d2/(d2-d6)
    va=d3*d6-d5*d4
    if va<=0 and (d4-d3)>=0 and (d5-d6)>=0:w=(d4-d3)/((d4-d3)+(d5-d6));return 1-w,w
    q=1/(va+vb+vc);return vb*q,vc*q
@njit(parallel=True,cache=True)
def _near(Q,P0,E1,E2,idx,L,R,S,E,BL,BH):
    n=len(Q);d_=np.zeros(n);i_=np.zeros(n,np.int64);u=np.zeros(n);v=np.zeros(n)
    for k in prange(n):
        p=Q[k];st=np.empty(96,np.int64);sp=1;st[0]=0;best=1e18;bi=-1;bu=0.;bv=0.
        while sp:
            sp-=1;a=st[sp];s=0.
            for d in range(3):
                q=max(BL[a,d]-p[d],0.,p[d]-BH[a,d]);s+=q*q
            if s>=best:continue
            if L[a]>=0:
                l=L[a];r=R[a];sl=0.;sr=0.
                for d in range(3):
                    q=max(BL[l,d]-p[d],0.,p[d]-BH[l,d]);sl+=q*q;q=max(BL[r,d]-p[d],0.,p[d]-BH[r,d]);sr+=q*q
                if sl<sr:st[sp]=r;st[sp+1]=l
                else:st[sp]=l;st[sp+1]=r
                sp+=2;continue
            for q_ in range(S[a],E[a]):
                i=idx[q_];x,y=_tri(p,P0[i],E1[i],E2[i]);s=0.
                for d in range(3):
                    q=P0[i,d]+E1[i,d]*x+E2[i,d]*y-p[d];s+=q*q
                if s<best:best=s;bi=i;bu=x;bv=y
        d_[k]=np.sqrt(best);i_[k]=bi;u[k]=bu;v[k]=bv
    return d_,i_,u,v
def tris(F):
    if isinstance(F,np.ndarray) and F.ndim==2 and F.shape[1]==3:return F.astype(np.int64)
    T=[]
    for f in F:
        for k in range(1,len(f)-1):T.append((f[0],f[k],f[k+1]))
    return np.array(T,np.int64)
class Tree:
    def __init__(s,V,F):
        s.V=np.asarray(V,float);s.T=tris(F);a,b,c=s.V[s.T[:,0]],s.V[s.T[:,1]],s.V[s.T[:,2]];s.P0=a.copy();s.E1=b-a;s.E2=c-a;lo=np.minimum(np.minimum(a,b),c);hi=np.maximum(np.maximum(a,b),c);s.B=_build((a+b+c)/3,lo,hi)
    def ray(s,O,D,tmax=1e9,anyhit=False):
        O=np.ascontiguousarray(O,float);D=np.ascontiguousarray(D,float);return _rays(O,D,np.broadcast_to(np.asarray(tmax,float),(len(O),)).copy(),s.P0,s.E1,s.E2,*s.B,anyhit)
    def near(s,Q):return _near(np.ascontiguousarray(Q,float),s.P0,s.E1,s.E2,*s.B)
    def at(s,i,u,v,X=None):
        X=s.V if X is None else X;t=s.T[i];w=(1-u-v);sh=(-1,)+(1,)*(X.ndim-1);return X[t[:,0]]*w.reshape(sh)+X[t[:,1]]*u.reshape(sh)+X[t[:,2]]*v.reshape(sh)
def vnormals(V,T):
    f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);N=np.zeros_like(V)
    for k in range(3):
        for d in range(3):N[:,d]+=np.bincount(T[:,k],f[:,d],len(V))
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-14)[:,None]
def ao(P,N,trees,n=32,reach=.6,ground=.45,seed=3,bias=.0015):
    # сколько неба видит точка; дальние заслоны слабее близких
    rng=np.random.default_rng(seed);o=np.zeros(len(P));u=rng.normal(size=(n,3));u/=np.linalg.norm(u,axis=1)[:,None]
    for d in u:
        q=d+N*1.02;q/=np.linalg.norm(q,axis=1)[:,None];h=np.zeros(len(P))
        for t in trees:
            r,i,_,_=t.ray(P+N*bias,q,reach);h=np.maximum(h,np.where(i>=0,1-.55*(r/reach)**.7,0))
        h=np.maximum(h,np.where(q[:,1]<-.02,ground*np.clip(-q[:,1]*1.6,0,1),0));o+=h
    return np.clip(1-o/n,0,1)
if __name__=='__main__':
    import time;rng=np.random.default_rng(1);V=rng.random((30000,3));T=np.arange(30000).reshape(-1,3);V[T[:,1]]=V[T[:,0]]+rng.normal(size=(10000,3))*.01;V[T[:,2]]=V[T[:,0]]+rng.normal(size=(10000,3))*.01;t=Tree(V,T);O=rng.random((200000,3));D=rng.normal(size=(200000,3));D/=np.linalg.norm(D,axis=1)[:,None]
    for _ in range(2):a=time.time();r=t.ray(O,D,.3);print('лучей в секунду',round(200000/(time.time()-a)));a=time.time();r=t.near(O);print('ближайших в секунду',round(200000/(time.time()-a)))
