# цифровая глина: тела из мягко слитых объёмов, штрихи-мышцы, вычитания; всё считается в точках, поэтому деталь любая
import numpy as np
from numba import njit,prange
from skimage.measure import marching_cubes
class Clay:
    def __init__(s):s.K=[];s.A=[];s.B=[]            # K: вид; A: числа; B: ломаные
    def ell(s,c,r,R=None,k=.03,op=1):
        R=np.eye(3) if R is None else np.array(R,float);c=np.array(c,float);r=np.array(r,float)
        s.K.append((0,op,len(s.B),0));s.A.append(np.r_[c,r,R.ravel(),k,r.max()]);return s
    def tube(s,P,a,b,side=(1,0,0),k=.03,op=1,n=8,cap=1.):
        """ломаная сглаживается; a — полуширина вдоль side, b — поперёк"""
        P=np.array(P,float);a=np.broadcast_to(np.array(a,float),(len(P),));b=np.broadcast_to(np.array(b,float),(len(P),));Q=spl(np.c_[P,a,b],n);i=len(s.B);side=np.array(side,float)
        for q in Q:s.B.append(q)
        c=(Q[:,:3].min(0)+Q[:,:3].max(0))/2;rr=np.linalg.norm(Q[:,:3]-c,axis=1).max()+max(Q[:,3].max(),Q[:,4].max())
        s.K.append((1,op,i,len(Q)));s.A.append(np.r_[c,side,cap,np.zeros(8),k,rr]);return s
    def stroke(s,P,h,r,n=8,flat=0):
        """штрих: h>0 — валик, h<0 — борозда; r — ширина"""
        P=np.array(P,float);h=np.broadcast_to(np.array(h,float),(len(P),));r=np.broadcast_to(np.array(r,float),(len(P),));Q=spl(np.c_[P,h,r],n) if len(P)>1 else np.c_[P,h,r];i=len(s.B)
        for q in Q:s.B.append(q)
        c=(Q[:,:3].min(0)+Q[:,:3].max(0))/2;rr=np.linalg.norm(Q[:,:3]-c,axis=1).max()+3*Q[:,4].max()
        s.K.append((3 if flat else 2,1,i,len(Q)));s.A.append(np.r_[c,flat,np.zeros(11),0,rr]);return s
    def pack(s):return np.array(s.K,np.int64),np.array(s.A,float),np.array(s.B if s.B else np.zeros((1,5)),float)
    def f(s,P,mirror=True):
        K,A,B=s.pack();P=np.array(P,float).reshape(-1,3)
        if mirror:P=np.c_[np.abs(P[:,0]),P[:,1:]]
        return ev(P,K,A,B)
    def grad(s,P,e=2e-4,mirror=True):
        g=np.zeros_like(P)
        for i in range(3):
            d=np.zeros(3);d[i]=e;g[:,i]=(s.f(P+d,mirror)-s.f(P-d,mirror))/(2*e)
        return g
    def mesh(s,lo,hi,h,mirror=True,seam=True):
        """сетка с шагом h; при mirror считается половина x>=0 и отражается"""
        lo=np.array(lo,float);hi=np.array(hi,float)
        if mirror:lo[0]=-2*h
        n=np.ceil((hi-lo)/h).astype(int)+1;K,A,B=s.pack();F=grid(lo,n,h,K,A,B,mirror)
        V,T,_,_=marching_cubes(F,0.);V=V*h+lo
        for _ in range(3):
            g=s.grad(V,mirror=mirror);V=V-(s.f(V,mirror)/np.maximum((g**2).sum(1),.2))[:,None]*g
        if mirror:
            m=V[T][:,:,0].max(1)>1e-9;T=T[m];V[:,0]=np.where(V[:,0]<h*.35,0,V[:,0]);V2=V*[-1,1,1];n0=len(V);z=V[:,0]==0;mp=np.arange(n0)+n0;mp[z]=np.arange(n0)[z];T2=mp[T][:,::-1];V=np.vstack([V,V2]);T=np.vstack([T,T2]);V,T=clean(V,T)
        return V,T
def clean(V,T):
    T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])];u,i=np.unique(T,return_inverse=True);return V[u],i.reshape(-1,3)
def spl(Q,n):
    """Catmull-Rom"""
    if len(Q)<3 or n<2:
        if len(Q)<2:return Q
        t=np.linspace(0,1,n+1)[:,None];return np.vstack([Q[i]+(Q[i+1]-Q[i])*t[:-1] for i in range(len(Q)-1)]+[Q[-1:]])
    X=np.vstack([2*Q[0]-Q[1],Q,2*Q[-1]-Q[-2]]);o=[]
    for i in range(1,len(X)-2):
        a,b,c,d=X[i-1],X[i],X[i+1],X[i+2]
        for t in np.arange(n)/n:o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(Q[-1]);o=np.array(o);lo=Q[:,3:].min(0);hi=Q[:,3:].max(0);o[:,3:]=np.clip(o[:,3:],lo,hi);return o
@njit(cache=True,fastmath=True)
def one(x,y,z,K,A,B):
    d=1e3
    for i in range(len(K)):
        ty,op,b0,bn=K[i];a=A[i];cx,cy,cz=x-a[0],y-a[1],z-a[2];k=a[15];q=np.sqrt(cx*cx+cy*cy+cz*cz)-a[16]
        if ty==3:
            q=np.sqrt(cy*cy+cz*cz)-a[16]
        if ty>=2:
            if q>0 or (ty==3 and x<a[3]):continue
            fl=0. if ty==3 else 1.
            m=0.;best=1e9
            # по ломаной: ближайшая точка, высота и ширина в ней
            if bn==1:
                p=B[b0];r2=(fl*(x-p[0])**2+(y-p[1])**2+(z-p[2])**2)/(p[4]*p[4]);d-=p[3]*np.exp(-r2);continue
            for j in range(b0,b0+bn-1):
                p=B[j];w=B[j+1];ex,ey,ez=fl*(w[0]-p[0]),w[1]-p[1],w[2]-p[2];L=ex*ex+ey*ey+ez*ez+1e-12;t=(fl*(x-p[0])*ex+(y-p[1])*ey+(z-p[2])*ez)/L;t=min(1.,max(0.,t));u=fl*(x-p[0]-ex*t)**2+(y-p[1]-ey*t)**2+(z-p[2]-ez*t)**2
                r=p[4]+(w[4]-p[4])*t;u/=r*r
                if u<best:best=u;m=p[3]+(w[3]-p[3])*t
            d-=m*np.exp(-best);continue
        if op>0 and q>d+k:continue
        if op<0 and q>-d+k and q>0:continue
        if ty==0:
            u=cx*a[6]+cy*a[7]+cz*a[8];v=cx*a[9]+cy*a[10]+cz*a[11];w_=cx*a[12]+cy*a[13]+cz*a[14]
            k0=np.sqrt((u/a[3])**2+(v/a[4])**2+(w_/a[5])**2);k1=np.sqrt((u/a[3]**2)**2+(v/a[4]**2)**2+(w_/a[5]**2)**2)
            e=k0*(k0-1)/k1 if k1>1e-9 else -min(a[3],a[4],a[5])
        else:
            sx,sy,sz=a[3],a[4],a[5];best=1e18;bj=b0;bt=0.
            for j in range(b0,b0+bn-1):
                p=B[j];w=B[j+1];ex,ey,ez=w[0]-p[0],w[1]-p[1],w[2]-p[2];L2=ex*ex+ey*ey+ez*ez+1e-12;t=((x-p[0])*ex+(y-p[1])*ey+(z-p[2])*ez)/L2;tt=min(1.,max(0.,t));u=(x-p[0]-ex*tt)**2+(y-p[1]-ey*tt)**2+(z-p[2]-ez*tt)**2
                if u<best:best=u;bj=j;bt=tt
            j=bj;tt=bt;p=B[j];w=B[j+1];ex,ey,ez=w[0]-p[0],w[1]-p[1],w[2]-p[2];L=np.sqrt(ex*ex+ey*ey+ez*ez)+1e-12;ex/=L;ey/=L;ez/=L;gx,gy,gz=x-p[0]-ex*L*tt,y-p[1]-ey*L*tt,z-p[2]-ez*L*tt;ra=p[3]+(w[3]-p[3])*tt;rb=p[4]+(w[4]-p[4])*tt
            # касательная плавно от звена к звену
            if tt<.5 and j>b0:
                o_=B[j-1];fx,fy,fz=p[0]-o_[0],p[1]-o_[1],p[2]-o_[2];M=np.sqrt(fx*fx+fy*fy+fz*fz)+1e-12;c_=.5-tt;tx,ty_,tz=ex*(1-c_)+fx/M*c_,ey*(1-c_)+fy/M*c_,ez*(1-c_)+fz/M*c_
            elif tt>=.5 and j<b0+bn-2:
                o_=B[j+2];fx,fy,fz=o_[0]-w[0],o_[1]-w[1],o_[2]-w[2];M=np.sqrt(fx*fx+fy*fy+fz*fz)+1e-12;c_=tt-.5;tx,ty_,tz=ex*(1-c_)+fx/M*c_,ey*(1-c_)+fy/M*c_,ez*(1-c_)+fz/M*c_
            else:tx,ty_,tz=ex,ey,ez
            M=np.sqrt(tx*tx+ty_*ty_+tz*tz)+1e-12;tx/=M;ty_/=M;tz/=M
            h=sx*tx+sy*ty_+sz*tz;ux,uy,uz=sx-h*tx,sy-h*ty_,sz-h*tz;un=np.sqrt(ux*ux+uy*uy+uz*uz)+1e-12;ux/=un;uy/=un;uz/=un;vx,vy,vz=ty_*uz-tz*uy,tz*ux-tx*uz,tx*uy-ty_*ux
            pa=gx*ux+gy*uy+gz*uz;pb=gx*vx+gy*vy+gz*vz;end=(j==b0 and tt<=0.) or (j==b0+bn-2 and tt>=1.);pc=(gx*tx+gy*ty_+gz*tz) if end else 0.;rc=min(ra,rb)*a[6]
            k0=np.sqrt((pa/ra)**2+(pb/rb)**2+(pc/rc)**2);k1=np.sqrt((pa/ra**2)**2+(pb/rb**2)**2+(pc/rc**2)**2)
            e=k0*(k0-1)/k1 if k1>1e-9 else -min(ra,rb)
        if op>0:
            h=max(k-abs(d-e),0.)/k if k>0 else 0.;d=min(d,e)-h*h*k*.25
        else:
            e=-e;h=max(k-abs(d-e),0.)/k if k>0 else 0.;d=max(d,e)+h*h*k*.25
    return d
@njit(parallel=True,cache=True)
def ev(P,K,A,B):
    o=np.empty(len(P))
    for i in prange(len(P)):o[i]=one(P[i,0],P[i,1],P[i,2],K,A,B)
    return o
@njit(parallel=True,cache=True)
def grid(lo,n,h,K,A,B,mirror):
    F=np.empty((n[0],n[1],n[2]),np.float32);M=8;bx=(n[0]+M-1)//M;by=(n[1]+M-1)//M;bz=(n[2]+M-1)//M;R=h*M*.87*1.35+.012
    for t in prange(bx*by*bz):
        i=t//(by*bz);j=(t//bz)%by;k=t%bz;x=lo[0]+h*(i*M+3.5);y=lo[1]+h*(j*M+3.5);z=lo[2]+h*(k*M+3.5);c=one(abs(x) if mirror else x,y,z,K,A,B);far=abs(c)>R
        for a in range(i*M,min(n[0],i*M+M)):
            for b in range(j*M,min(n[1],j*M+M)):
                for e in range(k*M,min(n[2],k*M+M)):
                    if far:F[a,b,e]=c
                    else:
                        x=lo[0]+h*a;F[a,b,e]=one(abs(x) if mirror else x,lo[1]+h*b,lo[2]+h*e,K,A,B)
    return F
def rx(a):
    """поворот вокруг оси x (в плоскости y-z): строки — местные оси"""
    c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,s],[0,-s,c]])
