# грива, чёлка, хвост прядями; картинка прядей
import sys;sys.path.insert(0,'/home/claude/janly')
from at import *
import cv2
def crest(c,zs):
    """верх шеи по оси: высота для каждого z"""
    y=np.full(len(zs),2.02);P=np.c_[0*zs,y,zs]
    for _ in range(60):f=c.f(P);P[:,1]-=np.clip(f*.8,-.02,.05)
    return P
def lay(c,R,d0,L,off,n,grav=(0,-1.,-.10),stiff=.55,side=0):
    """каждая прядь ложится по телу: R — корни, d0 — куда растёт, L — длина, off — на сколько над кожей"""
    P=[R];p=R.copy();d=d0/np.linalg.norm(d0,axis=1)[:,None];g=np.array(grav,float);g=np.broadcast_to(g/np.linalg.norm(g),d.shape);h=(L/n)[:,None]
    for k in range(n):
        u=(k+1)/n;d=d*(stiff*(1-.5*u))+g*(1-stiff*(1-.5*u));d/=np.linalg.norm(d,axis=1)[:,None];q=p+d*h
        for _ in range(4):
            f=c.f(q);o=off*min(1,.35+u*1.3);m=f<o
            if not m.any():break
            G=c.grad(q[m],2e-3);G/=np.maximum(np.linalg.norm(G,axis=1),1e-6)[:,None];q[m]+=G*(o[m]-f[m])[:,None]
        d=(q-p);d/=np.linalg.norm(d,axis=1)[:,None];q=p+d*h;P.append(q);p=q
    return np.stack(P,1)
def ribbons(P,W0,W1,tile,cols=2,arch=.012,across=None,rng=None,flip=None,out=None):
    """полосы вдоль прядей: P — (сколько, точек, 3); across — куда ширина; tile — номер пряди на картинке (0..7)"""
    m,n,_=P.shape;V=[];U=[];T=[];Q=[];o=0;t=np.linspace(0,1,n)
    for i in range(m):
        d=np.gradient(P[i],axis=0);d/=np.linalg.norm(d,axis=1)[:,None];a=across[i]-(d*across[i]).sum(1)[:,None]*d if across.ndim==2 else across[i]-(d*across[i]).sum(1)[:,None]*d;a/=np.maximum(np.linalg.norm(a,axis=1),1e-6)[:,None];nn=np.cross(d,a);w=W0[i]+(W1[i]-W0[i])*t;f=flip[i] if flip is not None else 0
        if out is not None:
            s=np.sign((nn*out[i]).sum(1));nn*=np.where(s==0,1,s)[:,None]
        for k in range(cols+1):
            u=k/cols;x=(u-.5);V.append(P[i]+a*(w*x)[:,None]-nn*(arch*(2*x)**2*np.minimum(1,t*3))[:,None]);uu=(1-u if f else u);U.append(np.c_[np.full(n,(tile[i]%4+.02+.96*uu)/4),(tile[i]//4+.006+.988*t)/2]);Q.append(t)
        for k in range(cols):
            for j in range(n-1):A_=o+k*n+j;T+=[[A_,A_+n,A_+1],[A_+1,A_+n,A_+n+1]]
        o+=(cols+1)*n
    return np.vstack(V),np.vstack(U),np.array(T),np.hstack(Q)
def mane(c,lod=0,seed=4):
    """на обе стороны, на левую гуще; возвращает точки, корень каждой, развёртку, треугольники, долю длины, нормали"""
    rng=np.random.default_rng(seed);A=[]
    N_=((22,9,3),(10,6,2),(4,4,1))[lod][0];K=((22,9,3),(10,6,2),(4,4,1))[lod][1];cols=((22,9,3),(10,6,2),(4,4,1))[lod][2];cols=min(cols,2)
    for side,layers in((1,(0,1) if lod<2 else (0,)),(-1,(0,1) if lod==0 else (0,))):
        for ly in layers:
            m=N_ if lod else N_;s=(np.arange(m)+.5+(rng.random(m)-.5)*.5)/m;z=1.045-s*(1.045-.475);R=crest(c,z);tan=np.gradient(R,axis=0);tan/=np.linalg.norm(tan,axis=1)[:,None]
            L=np.interp(s,[0,.12,.35,.65,.85,1],[.30,.39,.47,.44,.33,.20])*(.82+.36*rng.random(m))*(1. if ly==0 else .80)*(1. if side>0 else .86);R=R+np.array([side,0,0])*(.004+.010*ly)-np.array([0,.012,0]);d0=np.c_[np.full(m,side*(.55+.25*ly)),np.full(m,.85-.25*ly),(rng.random(m)-.5)*.5-.10]
            off=np.full(m,.010+.012*ly)+rng.random(m)*.008;P=lay(c,R,d0,L,off,K-1,grav=(0,-1.,-.18+.0*ly),stiff=.62);
            # пряди слегка расходятся и вьются
            j=np.linspace(0,1,K)[None,:]**1.5;P=P+tan[:,None]*((rng.random((m,1))-.5)*.10*j+.010*np.sin(np.linspace(0,1,K)[None,:]*(5+3*rng.random((m,1)))+rng.random((m,1))*6)*j)[:,:,None]
            w=.62/m*(2.5 if ly==0 else 2.1);G=c.grad(P.reshape(-1,3),4e-3).reshape(P.shape);G/=np.maximum(np.linalg.norm(G,axis=2),1e-6)[:,:,None]
            V,U,T,t=ribbons(P,np.full(m,w),np.full(m,w*.82),rng.integers(0,4,m)+4*rng.integers(0,2,m)*0,cols,.010,tan,rng,rng.random(m)<.5,G);A.append((V,U,T,t,np.repeat(R,K*(cols+1),0),'mane'))
    # чёлка
    m,K,cols=((9,8,2),(5,5,1),(2,4,1))[lod];x=(np.linspace(-1,1,m)+(rng.random(m)-.5)*.25)*.030;R=np.c_[x,np.full(m,1.90),np.full(m,1.060)+rng.random(m)*.02]
    for _ in range(50):R[:,1]-=np.clip(c.f(R)*.8,-.02,.05)
    R[:,1]-=.006;L=(.20+.13*rng.random(m))*(1-.35*np.abs(np.linspace(-1,1,m)));d0=np.c_[x*2.5,np.full(m,.35),np.full(m,.95)];P=lay(c,R,d0,L,np.full(m,.008)+rng.random(m)*.012,K-1,grav=(0,-1.,.42),stiff=.42);P[:,:,0]+=(np.linspace(0,1,K)[None,:]**1.4)*(x*.5+(rng.random(m)-.5)*.035)[:,None]
    G=c.grad(P.reshape(-1,3),4e-3).reshape(P.shape);G/=np.maximum(np.linalg.norm(G,axis=2),1e-6)[:,:,None];V,U,T,t=ribbons(P,np.full(m,.052 if lod<2 else .09),np.full(m,.036 if lod<2 else .06),rng.integers(0,4,m),cols,.008,np.tile([1.,0,0],(m,1)),rng,rng.random(m)<.5,G);A.append((V,U,T,t,np.repeat(R,K*(cols+1),0),'fore'));return A
DOCK=np.array([(0,1.395,-.580),(0,1.372,-.640),(0,1.305,-.702),(0,1.18,-.735),(0,1.04,-.752)])
def tail(c,lod=0,seed=9):
    rng=np.random.default_rng(seed);m,K,cols=((26,10,2),(10,7,1),(4,5,1))[lod];s=np.sort(rng.random(m))**.8;s[0]=0;at=lambda q:np.array([np.interp(q,np.linspace(0,1,5),DOCK[:,k]) for k in range(3)]).T
    a=rng.random(m)*2*np.pi;a=np.where(rng.random(m)<.6,a,np.pi+(rng.random(m)-.5)*2.4);C=at(s);r0=np.interp(s,[0,1],[.026,.012]);e=np.c_[np.sin(a),.25*np.cos(a),np.cos(a)];R=C+e*r0[:,None];end=.30+.22*rng.random(m)**1.3;P=[];t=np.linspace(0,1,K)
    for i in range(m):
        rr=np.interp(t,[0,.25,.55,.85,1],[.0,.040,.066,.050,.028])*(.6+.8*rng.random());path=np.zeros((K,3));y0=R[i,1];path[:,1]=y0-(y0-end[i])*t**1.15*1.0;zc=np.interp(-path[:,1],-DOCK[::-1,1][::-1]*1.,DOCK[:,2]);zc=np.where(path[:,1]<1.04,-.752-.030*np.clip((1.04-path[:,1])/.7,0,1),zc);path[:,2]=zc;path[:,0]=0
        path+=e[i][None]*(r0[i]*(1-t)+rr)[:,None]+np.c_[.012*np.sin(t*6+rng.random()*6)*t,0*t,.012*np.sin(t*5+rng.random()*6)*t];path[0]=R[i];P.append(path)
    P=np.array(P)
    # не проваливаться в ляжки
    q=P.reshape(-1,3);tt=np.tile(t,m)
    for _ in range(4):
        f=c.f(q);k=(f<.012)&(tt>.12)&(q[:,1]<1.30)
        if not k.any():break
        q[k,2]-=np.clip(.014-f[k],0,.03)
    P=q.reshape(P.shape);O_=np.stack([e]*K,1);V,U,T,t_=ribbons(P,np.full(m,.050 if lod<2 else .09),np.full(m,.062 if lod<2 else .10),rng.integers(0,4,m)+4,cols,.012,np.cross(e,[0,1.,0])+1e-6,rng,rng.random(m)<.5,O_);return[(V,U,T,t_,np.repeat(R,K*(cols+1),0),'tail')]
def strands(W=1024,HH=1024,seed=2):
    """восемь полос по 256×512: сверху грива (концы раньше редеют), снизу хвост; яркость и прозрачность"""
    ss_=3;rng=np.random.default_rng(seed);A=np.zeros((HH,W),np.float32);L=np.full((HH,W),.5,np.float32);w,h=W//4,HH//2
    for k in range(8):
        a=np.zeros((h*ss_,w*ss_),np.float32);l=np.full((h*ss_,w*ss_),.45,np.float32);tail_=k>=4;n=300;cl=rng.random((26,3))
        for i in range(n):
            q=cl[rng.integers(0,26)];x0=.5+(rng.random()-.5)*.94;x1=x0+(q[0]*.94+.03-x0)*.35+(rng.random()-.5)*.05;t1=(.80+.20*rng.random()) if tail_ else (.62+.38*rng.random()**.7);t1=min(t1,.985-.25*abs(x0-.5)**2*(1 if not tail_ else .4));t=np.linspace(0,t1,28);x=x0+(x1-x0)*t**1.3+.010*np.sin(t*(7+5*q[1])+q[2]*6)*t+.004*np.sin(t*23+rng.random()*6)*t;x=.5+(x-.5)*(1-.22*t**2 if not tail_ else 1-.10*t);pts=np.c_[x*w*ss_,t*h*ss_].astype(np.float32);b=float(np.clip(.52+.20*(q[1]-.5)+rng.normal()*.13,.12,.98));th=max(1,int(round(ss_*(.75+.6*rng.random()))))
            for j in range(27):
                f=b*(.74+.26*np.sin(min(1.,t[j]*4)*1.57));cv2.line(l,tuple(int(v) for v in pts[j]),tuple(int(v) for v in pts[j+1]),f,th,cv2.LINE_AA);cv2.line(a,tuple(int(v) for v in pts[j]),tuple(int(v) for v in pts[j+1]),1.,th,cv2.LINE_AA)
        a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);l=cv2.resize(l,(w,h),interpolation=cv2.INTER_AREA);y,x=k//4*h,k%4*w;A[y:y+h,x:x+w]=a;L[y:y+h,x:x+w]=l
    # цвет под прозрачным — ближайшей пряди
    from scipy import ndimage as nd
    m=A>.35;i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);return L[i[0],i[1]],np.clip(A*1.15,0,1)
if __name__=='__main__':
    from vid import *;from nizkaya import *
    c=whole(detail=False);LL=pickle.load(open('low.pkl','rb'));I=[]
    for lod in(0,1):
        V,T=LL[lod];V2=np.vstack([V,V*[-1,1,1]]);T2=np.vstack([T,T[:,::-1]+len(V)]);H_=mane(c,lod)+tail(c,lod);VV=[V2];TT=[T2];col=[np.tile([.62,.45,.33],(len(V2),1))];o=len(V2)
        for v,u,t,q,r,n in H_:VV.append(v);TT.append(t+o);o+=len(v);col.append(np.tile([.10,.08,.07],(len(v),1))+u[:,:1]*.0+(np.random.default_rng(len(v)).random(len(v))[:,None])*.12)
        print('подробность',lod,'прядей треугольников',sum(len(t) for _,_,t,_,_,_ in H_));V_=np.vstack(VV);T_=np.vstack(TT);N_=normals(V_,T_);C_=np.vstack(col);T_=np.vstack([T_,T_[len(T2):,::-1]]);I+=[view(V_,T_,(2.6,1.35,3.4),(0,.98,.12),30,900,700,col=C_),view(V_,T_,(-3.4,1.6,-1.6),(0,1.0,.1),30,900,700,col=C_)]
    l,a=strands();cv2.imwrite('strands.png',np.dstack([l*255,l*255,l*255,a*255]).astype(np.uint8));I.append(cv2.resize((np.dstack([l*a]*3)*255).astype(np.uint8),(900,700)));cv2.imwrite('zhal.jpg',sheet(I,2),[1,85])
