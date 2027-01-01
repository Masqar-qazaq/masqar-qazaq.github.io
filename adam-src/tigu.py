# крой: халат, платье, рубаха вокруг тела — полотно нужной ширины, вырезы, пояс; дальше kiim.simulate
from kiim import *
from scipy.spatial import ConvexHull
ARMB=('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky')
AW=WT[:,[j for j,b in enumerate(BN) if b.startswith(ARMB)]].sum(1)
def hull(V,y,dy=.014,n=72,c=None):
    b=ids('body');p=V[b][(abs(V[b][:,1]-y)<dy)&(AW[b]<.5)][:,[0,2]];h=p[ConvexHull(p).vertices];c=np.array([0,(p[:,1].max()+p[:,1].min())/2]) if c is None else c;A=np.linspace(-np.pi,np.pi,n,endpoint=False);D=np.c_[np.sin(A),np.cos(A)];R=np.zeros(n)
    for i in range(len(h)):
        a=h[i]-c;b_=h[(i+1)%len(h)]-c;e=b_-a
        for k,d in enumerate(D):
            de=d[0]*-e[1]+d[1]*e[0]
            if abs(de)<1e-12:continue
            t=(a[0]*-e[1]+a[1]*e[0])/de;s=(d[0]*a[1]-d[1]*a[0])/de
            if t>0 and -1e-9<=s<=1+1e-9:R[k]=max(R[k],t)
    return c,A,R
def shell(L,n=72):
    # L: (y, центр(x,z), радиусы по углам) снизу вверх
    V=[];F=[];A=np.linspace(-np.pi,np.pi,n,endpoint=False)
    for y,c,R in L:V+=[(c[0]+np.sin(a)*r,y,c[1]+np.cos(a)*r) for a,r in zip(A,R)]
    for j in range(len(L)-1):
        for i in range(n):a=j*n+i;b=j*n+(i+1)%n;F.append((a,b,b+n,a+n))
    F.append(tuple(range(n))[::-1]);F.append(tuple((len(L)-1)*n+i for i in range(n)));return np.array(V),F
def robe(V,hem=.30,ease=(.045,.05,.055),flare=(.06,.09),sleeve=(.084,.074,.062),over=.045,slit=.012,vneck=(.052,.17,.012),belt=.03,cinch=.016,vox=.0088,cuff=None,neck=.002,shoulder=.048,nfold=0,fold=.0,sl_from=None,waistless=False,hipk=1.):
    # ease — запас ткани на груди, талии и бёдрах; flare — расклёш к подолу (бока, перёд-зад)
    H,T=heads(V);wy=H['spine_01'][1]+belt;sh=H['upperarm_l'];hy=H['thigh_l'][1]+.02;A=np.linspace(-np.pi,np.pi,72,endpoint=False);L=[];cz=hull(V,hy)[0]
    base=hull(V,hy,c=np.array([0,cz[1]]))[2]+ease[2]*hipk
    for q in(0,.25,.5,.75,1):
        y=hem+(hy-.08-hem)*q;k=(1-q);R=base+k*(flare[0]*np.abs(np.sin(A))+flare[1]*np.abs(np.cos(A)));R=R*(1+fold*k**.7*np.sin(A*nfold+1.3*np.sin(A*2+.7))) if nfold else R;L.append((y,(0,cz[1]),R))
    L.append((hy,(0,cz[1]),base))
    for y,e in((wy-.05,ease[1]),(wy,ease[1]),(wy+.05,ease[1]),((wy+sh[1])/2,ease[0]),(sh[1]-.075,ease[0]),(sh[1]-.03,ease[0]*.9)):c,_,R=hull(V,y);L.append((y,c,R+e))
    ny=H['neck_01'];c=L[-1][1];ell=lambda rx,rz:1/np.sqrt((np.sin(A)/rx)**2+(np.cos(A)/rz)**2);L.append((sh[1]+shoulder-.012,(0,c[1]-.012),ell(abs(sh[0])+.012,.088)));L.append((ny[1]+.016,(0,ny[2]+.010),ell(.075,.080)));P=[shell(L)]
    for s,sg in(('l',1),('r',-1)):
        a,b,c=H['upperarm_'+s],H['lowerarm_'+s],H['hand_'+s];d=(c-b)/np.linalg.norm(c-b);r0,r1,r2=sleeve;p0=a+(a-b)*.12;P.append(tube([p0,a,a+(b-a)*.35,a+(b-a)*.7,b,b+(c-b)*.5,c,c+d*(over+.012)],[(r0*.86,r0*.96),(r0,r0*1.15),(r0*.98,r0*1.1),((r0+r1)/2,(r0+r1)/2*1.06),(r1,r1*1.05),((r1+r2)/2,(r1+r2)/2),(r2,r2),(r2*(cuff or 1.),r2*(cuff or 1.))]))
    v,f=union(P,vox)
    ax={s:(H['lowerarm_'+s],H['hand_'+s]) for s in'lr'}
    def keep(p):
        if p[1]<hem+.012:return False
        for s,(e,h) in ax.items():
            d=(h-e)/np.linalg.norm(h-e);q=(p-h)@d
            if q>over and np.linalg.norm((p-h)-d*q)<.14:return False
        if p[1]>ny[1]+neck and abs(p[0])<.10:return False
        if vneck and p[2]>ny[2]:
            w,dp,x0=vneck;t=(p[1]-(ny[1]+neck-dp))/dp
            if t>0 and -w*t+x0*(1-t)<p[0]<w*t+x0*(1-t):return False
        if slit is not None and p[1]<wy-.028 and p[2]>.02 and abs(p[0]-slit)<vox*.52:return False
        return True
    v,f=cut(v,f,keep);v=hem_(v,f);pin=np.zeros(len(v));g=v.copy();c,A_,R=hull(V,wy)
    if not waistless:
        a=np.arctan2(v[:,0]-c[0],v[:,2]-c[1]);tgt=np.interp(a,A_,R,period=2*np.pi)+cinch;on=(abs(v[:,1]-wy)<.022)&(abs(v[:,0])<R.max()+.07);g[on,0]=c[0]+np.sin(a[on])*tgt[on];g[on,2]=c[1]+np.cos(a[on])*tgt[on];pin[on]=1
    nk=(v[:,1]>ny[1]-.010)&(abs(v[:,0])<.10)&(v[:,2]<ny[2]+.02);pin[nk]=1.;at=marks(v,H,wy,hem,slit,vneck,neck,over);w=at['vk']
    if w.max()>0:
        # ворот и кромка запаха лежат на груди ровно, как у настоящего воротника
        bi,bf=bodymesh(V);t=BVHTree.FromPolygons([Vector(p) for p in V[bi]],[tuple(q) for q in bf]);k=np.nonzero((w>0)&(pin<1))[0];out=.013*(wy/1.02)
        for i in k:
            q,n,_,_=t.find_nearest(Vector(v[i]));q=np.array(q);n=np.array(n);d=v[i]-q
            if d@n<0:n=-n
            g[i]=q+n*out
        g[k]=np.where((abs(v[k,1]-wy)<.05)[:,None],v[k],g[k]);k2=k[abs(v[k,1]-wy)>=.05];pin[k2]=w[k2]
        # соседние точки края вместе, без зубцов
        for _ in range(4):
            for i in k2:
                m=k2[np.linalg.norm(v[k2]-v[i],axis=1)<.016];g[i]=g[m].mean(0)+(v[i]-v[m].mean(0))*np.array([1,1,0])
    return v,f,pin,g,dict(wy=wy,hem=hem,ny=ny,slit=slit,vneck=vneck,neck=neck,over=over,at=at)
def seg(p,a,b):
    # расстояние до отрезка и путь вдоль него
    a=np.array(a,float);b=np.array(b,float);d=b-a;L=np.linalg.norm(d);d/=L;t=np.clip((p-a)@d,0,L);return np.linalg.norm(p-a-t[:,None]*d,axis=1),t,L
def marks(v,H,wy,hem,slit,vneck,neck,over):
    # разметка кроя, пока полотно не помялось: где кромка, сколько до неё, где правая пола уходит под левую
    n=len(v);far=np.full(n,9.);vk=np.zeros(n);edge=far.copy();along=np.zeros(n);step=far.copy();ny=H['neck_01'][1];cz=H['spine_02'][2];fr=v[:,2]>cz;p=v[:,:2]
    def take(d,s,k):
        nonlocal edge,along
        m=k&(d<edge);edge=np.where(m,d,edge);along=np.where(m,s,along)
    hands=[]
    for s,sg in(('l',1),('r',-1)):
        e,h=H['lowerarm_'+s],H['hand_'+s];d=(h-e)/np.linalg.norm(h-e);q=(v-h)@d;r=(v-h)-q[:,None]*d;near=(np.linalg.norm(r,axis=1)<.14)&(v[:,0]*sg>.18)&(q>-.40);u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(u,d);hands.append(near);take(over-q,np.arctan2(r@u,r@w)*.065,near)
    arm=hands[0]|hands[1];body=~arm;A=np.arctan2(v[:,0],v[:,2]-cz);R=np.hypot(v[:,0],v[:,2]-cz)
    if hem is not None:take(v[:,1]-hem,A*R,body&(v[:,1]<hem+.3))
    if vneck:
        w,dp,x0=vneck;t=ny+neck;b=(x0,t-dp);d,s,L=seg(p,(w,t),b);take(d,s,fr&body&(v[:,1]>t-dp-.02)&(v[:,0]>x0));d2,s2,_=seg(p,(-w,t),b);take(d2,s2,fr&body&(v[:,1]>t-dp-.02)&(v[:,0]<=x0))
        d,s3,_=seg(p,b,(x0,wy-.02));side=v[:,0]>=x0;vk=np.where(fr&body&((np.minimum(d,d2)<.013)&(v[:,1]>t-dp-.01)),1.,0.);k=fr&body&(v[:,1]<t-dp+.03)&(v[:,1]>wy-.03);vk=np.where(k&(d<.012),.75,vk);take(d,s3+L,k&side);step=np.where(k&(abs(v[:,0]-x0)<.09),v[:,0]-x0,step)
    if slit is not None:
        d,s,_=seg(p,(slit,wy),(slit,hem or 0));take(d,s+.5,fr&body&(v[:,1]<wy))
    return dict(edge=edge,along=along,step=step,arc=A*R,ang=A,y=v[:,1].copy(),arm=arm.astype(float),vk=vk)
def steps(V,n=4,legs=None,**k):
    bi,bf=bodymesh(V);return[(t,lbs(V,place(V,stance(V,t=t,**k) if t else {})[0])[bi],bf) for t in np.linspace(0,1,n)]
