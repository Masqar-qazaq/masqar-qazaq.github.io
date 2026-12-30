# тело зверя из округлых частей: каждая часть сидит на своей кости, части плавно сливаются, кожа — поверхность этого поля.
# Так форма получается своей породы, а движения остаются от скелета 0 A.D. (x — вбок, левый бок +x; y — вверх; z — к голове; метры)
import sys;sys.path[:0]=['/home/claude/mal/py','/home/claude/folk/bpy']
import numpy as np
from skimage.measure import marching_cubes
V=lambda *a:np.array(a,float)
def rotx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def roty(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rotz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def smin(a,b,k):h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
class Part:
    def __init__(s,kind,bone,k,h,box,f,t=None,bone2=None,cut=0):s.kind=kind;s.bone=bone;s.bone2=bone2;s.k=k;s.h=h;s.box=box;s.f=f;s.t=t;s.cut=cut
class Dene:
    def __init__(s,piv,k=.03,h=.03):s.L=[];s.piv=piv;s.k=k;s.h=h
    def cone(s,a,b,ra,rb,bone,bone2=None,k=None,h=None,sx=1.,cut=0):
        a,b=np.array(a,float),np.array(b,float);u=b-a;l=u@u+1e-12;q=np.array([1/sx,1,1]);a_,b_=a*q,b*q;u_=b_-a_;l_=u_@u_+1e-12
        t=lambda X:np.clip(((X*q-a_)@u_)/l_,0,1);f=lambda X:(lambda w:np.linalg.norm(X*q-a_-w[...,None]*u_,axis=-1)-(ra+(rb-ra)*w))(t(X));r=max(ra,rb)*max(1,sx);s.L.append(Part('cone',bone,k or s.k,h or s.h,(np.minimum(a,b)-r,np.maximum(a,b)+r),f,t,bone2,cut));return s
    def tube(s,C,R,bones,k=None,h=None,sx=1.):
        """цепь без вздутий на суставах: точки, толщина, кость у каждой точки"""
        C=np.array(C,float);R=np.array(R,float);q=np.array([1/sx,1,1]);A=C*q
        def seg(X):
            Y=X*q;b=None
            for i in range(len(C)-1):
                u=A[i+1]-A[i];t=np.clip(((Y-A[i])@u)/(u@u+1e-12),0,1);t_=t*t*(3-2*t) if False else t;d=np.linalg.norm(Y-A[i]-t[...,None]*u,axis=-1)-(R[i]+(R[i+1]-R[i])*t_)
                if b is None:b=d;w=t+i
                else:m=d<b;w=np.where(m,t+i,w);b=np.minimum(b,d)
            return b,w
        m=R.max()*max(1,sx);p=Part('tube',bones[0],k or s.k,h or s.h,(C.min(0)-m,C.max(0)+m),lambda X:seg(X)[0]);p.chain=bones;p.t=lambda X:seg(X)[1];s.L.append(p);return s
    def ball(s,c,r,bone,rot=None,k=None,h=None,cut=0):
        c,r=np.array(c,float),np.array(r,float)*np.ones(3);R=np.eye(3) if rot is None else rot
        def f(X):q=(X-c)@R;a=np.linalg.norm(q/r,axis=-1);b=np.linalg.norm(q/(r*r),axis=-1);return a*(a-1)/np.maximum(b,1e-9)
        m=r.max();s.L.append(Part('ball',bone,k or s.k,h or s.h,(c-m,c+m),f,None,None,cut));return s
    def leaf(s,a,b,w,th,bone,face=0.,k=None,h=None,curve=.9,cup=0.):
        """ухо-лепесток: от основания a к кончику b, w — полуширина у основания, th — толщина, face — куда развёрнуто; cup — вогнутость"""
        a,b=np.array(a,float),np.array(b,float);u=b-a;L=np.linalg.norm(u);u/=L;n=np.array([np.sin(face),0,np.cos(face)]);n-=u*(n@u);n/=np.linalg.norm(n);v=np.cross(u,n)
        def f(X):
            q=X-a;t=q@u;y=np.clip(t/L,0,1);x=q@v;z=q@n+cup*(1-y)*(1-np.minimum(1,(x/(w+1e-9))**2));W=w*(1-y)**curve;d=np.maximum(np.abs(x)-W,np.abs(z)-th*(1-.55*y));return np.maximum(d,np.maximum(-t-.004,t-L))
        r=w+th;s.L.append(Part('leaf',bone,k or s.k,h or s.h,(np.minimum(a,b)-r,np.maximum(a,b)+r),f));return s
    def two(s,fn):
        """одно и то же слева и справа"""
        for d,n in((1,'L'),(-1,'R')):fn(d,n)
        return s
    def field(s,X,parts=None):
        F=np.full(X.shape[:-1],9.)
        for p in parts or s.L:
            d=p.f(X);F=smin(F,d,p.k) if not p.cut else -smin(-F,d,p.k)
        return F
    def skin(s,step=.005,noise=None,pad=.03):
        lo=np.min([p.box[0] for p in s.L],0)-pad;hi=np.max([p.box[1] for p in s.L],0)+pad;lo[0]=-max(-lo[0],hi[0]);hi[0]=-lo[0];n=np.ceil((hi-lo)/step).astype(int)+1;n[0]|=1;lo[0]=-(n[0]-1)/2*step;ax=[lo[i]+np.arange(n[i])*step for i in range(3)];F=np.full(n,9.)
        for p in s.L:
            m=p.k+.02;i0=np.maximum(0,np.floor((p.box[0]-m-lo)/step).astype(int));i1=np.minimum(n,np.ceil((p.box[1]+m-lo)/step).astype(int)+1);sl=tuple(slice(a,b) for a,b in zip(i0,i1));G=np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)],indexing='ij'),-1);d=p.f(G);F[sl]=smin(F[sl],d,p.k) if not p.cut else -smin(-F[sl],d,p.k)
        if noise is not None:
            G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);b=np.abs(F)<.05;F[b]-=noise(G[b])
        P,T,_,_=marching_cubes(F,0.);return P*step+lo,T[:,::-1].astype(int)
    def weights(s,P,id):
        """вес кости — по близости её частей"""
        L=[p for p in s.L if not p.cut];D=np.array([p.f(P) for p in L]);m=D.min(0);W=np.zeros((len(P),len(id)))
        for p,d in zip(L,D):
            w=np.exp(-((d-m)/p.h)**2)
            if p.kind=='tube':
                t=p.t(P);i=np.clip(np.floor(t).astype(int),0,len(p.chain)-2);f=t-i;a=np.array([id[x] for x in p.chain]);n=np.arange(len(P));np.add.at(W,(n,a[i]),w*(1-f));np.add.at(W,(n,a[i+1]),w*f)
            elif p.bone2:t=p.t(P);W[:,id[p.bone]]+=w*(1-t);W[:,id[p.bone2]]+=w*t
            else:W[:,id[p.bone]]+=w
        W/=W.sum(1)[:,None];out=[]
        for w in W:
            o=np.argsort(-w)[:4];o=[j for j in o if w[j]>.03] or [int(o[0])];t=sum(w[j] for j in o);out.append([(int(j),float(w[j]/t)) for j in o])
        return out
def simple(P,T,n,focus=(),near=None):
    """упростить до n треугольников; focus — [(середина, радиус, во сколько раз беречь)]: место раздуваем, упрощаем и сдуваем обратно"""
    import pyfqmr
    P=np.array(P,float)
    def grow(r,R,g):return r*(1+(g-1)*np.clip(1-r/R,0,1)**.5*1.) if False else np.where(r<R,r*g,r+R*(g-1))
    for c,R,g in focus:
        d=P-c;r=np.linalg.norm(d,axis=1)+1e-12;P=c+d*(grow(r,R,g)/r)[:,None]
    q=pyfqmr.Simplify();q.setMesh(P,np.asarray(T,np.int32));q.simplify_mesh(target_count=n,aggressiveness=4,preserve_border=False,verbose=False);P,T,_=q.getMesh();P=np.array(P,float)
    for c,R,g in reversed(focus):
        d=P-c;r=np.linalg.norm(d,axis=1)+1e-12;b=np.where(r<R*g,r/g,r-R*(g-1));P=c+d*(b/r)[:,None]
    return P,np.array(T,int)
def snug(b,P,parts=None,n=3):
    """посадить точки точно на поверхность"""
    for _ in range(n):
        f=b.field(P,parts);e=2e-3;G=np.stack([(b.field(P+v,parts)-b.field(P-v,parts))/(2*e) for v in np.eye(3)*e],-1);l=(G**2).sum(1)+1e-9;P=P-G*np.clip(f/l,-.004,.004)[:,None]
    return P
def grad(b,P,parts=None):
    e=3e-3;G=np.stack([b.field(P+v,parts)-b.field(P-v,parts) for v in np.eye(3)*e],-1);return G/(np.linalg.norm(G,axis=1)[:,None]+1e-9)
