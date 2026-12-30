# запекаем подробную лепку в картинки для лёгкой сетки: рельеф, затенение, пряди шерсти, маски масти
import sys;sys.path.insert(0,'/home/claude/janly')
from setka import *
import xatlas,pickle,time,cv2
from numba import njit,prange
def weld_normals(V,T,mirror=True):
    """нормали как их посчитает страница: сумма площадей по совпавшим точкам, вместе с зеркальной половиной"""
    if mirror:P=np.vstack([V,V*[-1,1,1]]);Q=np.vstack([T,T[:,::-1]+len(V)])
    else:P,Q=V,T
    f=np.cross(P[Q[:,1]]-P[Q[:,0]],P[Q[:,2]]-P[Q[:,0]]);K=np.round(P*2000).astype(np.int64);_,g=np.unique(K,axis=0,return_inverse=True);g=g.ravel();N_=np.zeros((g.max()+1,3))
    for k in range(3):
        for d in range(3):N_[:,d]+=np.bincount(g[Q[:,k]],f[:,d],len(N_))
    N_/=np.maximum(np.linalg.norm(N_,axis=1),1e-12)[:,None];return N_[g][:len(V)]
def unwrap(V,T,S,pad=5,cost=2.6):
    """развёртка; V можно подать растянутой там, где нужна подробность (голова)"""
    def go(tu,brute):
        a=xatlas.Atlas();a.add_mesh(V.astype(np.float32),T.astype(np.uint32));co=xatlas.ChartOptions();co.max_cost=cost;co.normal_deviation_weight=1.2;co.roundness_weight=.05;co.straightness_weight=3.;co.normal_seam_weight=1.;po=xatlas.PackOptions();po.resolution=0;po.texels_per_unit=tu;po.padding=pad;po.bilinear=True;po.create_image=False;po.rotate_charts_to_axis=True;po.bruteForce=brute;a.generate(co,po);return a
    A3=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1).sum()/2;tu=S*np.sqrt(.72/A3);best=None
    for _ in range(9):
        a=go(tu,S<=1024);m=max(a.width,a.height)
        if m<=S and (best is None or tu>best[0]):best=(tu,a)
        tu*=(.985*S/m) if m>S else 1.03
        if best and m>S and tu<best[0]*1.01:break
    tu,a=best;vm,I,uv=a[0];print('  кусков',a.chart_count,'точка картинки, мм',round(1000/tu,2),'размер',a.width,a.height);return vm.astype(int),I.astype(int),uv*[a.width/S,a.height/S]
@njit(cache=True)
def uvrast(U,T,S,tid,ba,bb):
    for t in range(len(T)):
        a,b,c=T[t];x0,y0,x1,y1,x2,y2=U[a,0]*S,U[a,1]*S,U[b,0]*S,U[b,1]*S,U[c,0]*S,U[c,1]*S;ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(ar)<1e-12:continue
        for j in range(max(0,int(min(y0,y1,y2))-1),min(S-1,int(max(y0,y1,y2))+1)+1):
            for i in range(max(0,int(min(x0,x1,x2))-1),min(S-1,int(max(x0,x1,x2))+1)+1):
                px=i+.5;py=j+.5;u=((x1-px)*(y2-py)-(x2-px)*(y1-py))/ar;v=((x2-px)*(y0-py)-(x0-px)*(y2-py))/ar;w=1-u-v;m=min(u,v,w)
                if m>-1e-6:tid[j,i]=t;ba[j,i]=u;bb[j,i]=v
def eyeball(c):
    """глазное яблоко вровень с веками — для рельефа"""
    c.ell(EYE,(RE,RE,RE),k=.0006,op=1)
def full():
    c=whole();eyeball(c);return c
def project(c,P,N_,lim=.03):
    """по нормали лёгкой сетки — на подробную форму"""
    p=P.copy();t=np.zeros(len(p))
    for _ in range(7):
        f=c.f(p);g=c.grad(p,8e-4);d=(g*N_).sum(1);s=np.where(np.abs(d)>.25,-f/np.where(np.abs(d)>.25,d,1),-f);t=np.clip(t+np.clip(s,-.008,.008),-lim,lim);p=P+N_*t[:,None]
    for _ in range(3):g=c.grad(p,6e-4);p=p-(c.f(p)/np.maximum((g**2).sum(1),.3))[:,None]*g
    return p
def sky(c,P,N_,n=28,reach=.55,ground=.5,seed=3):
    """сколько неба видит точка"""
    rng=np.random.default_rng(seed);o=np.zeros(len(P));u=rng.normal(size=(n,3));u/=np.linalg.norm(u,axis=1)[:,None];W=np.zeros(len(P))
    for d in u:
        q=d+N_*1.02;q/=np.linalg.norm(q,axis=1)[:,None];h=np.zeros(len(P))
        for t in (.006,.016,.035,.07,.13,.23,.38,reach):
            f=c.f(P+N_*.002+q*t);h=np.maximum(h,np.clip(1-f/(t*.45),0,1)*(1-.45*t/reach))
        gy=np.where(q[:,1]<-.02,ground*np.clip(-q[:,1]*1.6,0,1),0);h=np.maximum(h,gy);o+=h;W+=1
    return np.clip(1-o/W,0,1)
@njit(parallel=True,cache=True)
def lic(Nz,FU,FV,tid,S,L,out):
    """вытягиваем шум вдоль шерсти: получаются пряди"""
    for j in prange(S):
        for i in range(S):
            if tid[j,i]<0:continue
            s=Nz[j,i];w=1.
            for sg in(-1.,1.):
                x=i+.5;y=j+.5;ti=tid[j,i]
                for k in range(L):
                    a=int(x);b=int(y)
                    if a<0 or b<0 or a>=S or b>=S:break
                    if tid[b,a]>=0:ti=tid[b,a]
                    else:break
                    x+=sg*FU[ti];y+=sg*FV[ti];a=int(x);b=int(y)
                    if a<0 or b<0 or a>=S or b>=S or tid[b,a]<0:break
                    q=1-(k+1)/(L+1);s+=Nz[b,a]*q;w+=q
            out[j,i]=s/w
def flow(P,N_):
    """куда лежит шерсть: по корпусу назад, по ногам вниз, по морде от носа к ушам"""
    y=P[:,1];z=P[:,2];s=(P-O)@D;h=(P-O)@N;head=np.clip((z-1.02)/.10,0,1)*np.clip((y-1.30)/.1,0,1);leg=np.clip((.86-y)/.22,0,1);neck=np.clip((z-.62)/.25,0,1)*(1-head)*(1-leg)
    F=np.tile([0,-.28,-1.],(len(P),1));F=F*(1-neck)[:,None]+np.array([0,-.75,-.75])*neck[:,None];F=F*(1-leg)[:,None]+np.array([0,-1.,-.10])*leg[:,None];F=F*(1-head)[:,None]+(-D*1.+np.array([.0,-.10,0]))*head[:,None]
    fl=np.clip(1-np.linalg.norm((P-np.array([.21,1.10,-.17]))*[0,1,1],axis=1)/.16,0,1);F=F*(1-fl)[:,None]+np.array([0,.9,.4])*fl[:,None] # завиток в паху
    F=F-(F*N_).sum(1)[:,None]*N_;return F/np.maximum(np.linalg.norm(F,axis=1),1e-6)[:,None]
def noise3(P,f,seed=0):
    """плавный шум по месту в пространстве"""
    q=P*f+seed*17.3;i=np.floor(q).astype(np.int64);t=q-i;t=t*t*(3-2*t);o=0
    def hsh(a,b,c_):x=(a*73856093)^(b*19349663)^(c_*83492791)^(seed*2654435);x=(x^(x>>13))*1274126177;return ((x^(x>>16))&0xffff)/65535.
    for a in(0,1):
        for b in(0,1):
            for c_ in(0,1):o=o+hsh(i[:,0]+a,i[:,1]+b,i[:,2]+c_)*np.abs(1-a-t[:,0])*np.abs(1-b-t[:,1])*np.abs(1-c_-t[:,2])
    return o
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def masks(P,N_):
    """маски масти: points — тёмные ноги, храп и круп хвоста; stripe — ремень по спине и полосы на ногах; belly — светлый низ; skin — голая кожа, копыто, глаз"""
    x,y,z=P.T;n1=noise3(P,14,1);n2=noise3(P,45,2);s=(P-O)@D;h=(P-O)@N;head=ss(1.0,1.12,z)*ss(1.30,1.42,y);jit=(n1-.5)*.16+(n2-.5)*.06
    legs=1-ss(.36,.68,y+jit);muz=head*ss(.36,.53,s+.25*jit);pts=np.maximum(legs,muz);
    d=np.linalg.norm(P-EL,axis=1);pts=np.maximum(pts,(1-ss(.026,.050,d))*.8);knee=.35*head*ss(-.06,.0,h)*ss(.05,.3,s)*(1-ss(.0,.05,x));pts=np.maximum(pts,knee)
    top=ss(.2,.7,N_[:,1]);st=np.exp(-((x+(n2-.5)*.006)/.017)**2)*top*ss(-.72,-.60,z)*(1-ss(.50,.62,z));bars=(np.sin(y*95+n1*3)>.35)*ss(.42,.52,y)*(1-ss(.66,.82,y))*.6;cross=np.exp(-((z-.47+.12*(1.42-y))/.020)**2)*ss(1.18,1.40,y)*.35;stripe=np.clip(np.maximum(np.maximum(st,bars*(np.abs(x)>.05)),cross),0,1)
    belly=np.clip(ss(.05,.75,-N_[:,1])*ss(.62,.80,y)+.55*ss(1.10,.86,y)*ss(.70,.78,y),0,1)*(1-head);belly=np.maximum(belly,ss(.35,.95,-N_[:,0]*np.sign(x+1e-9))*ss(.55,.75,y)*(1-head)*.8)
    ring=head*np.exp(-((s-.40)/.045)**2)*.7;er=np.exp(-((d-.052)/.014)**2)*.55;belly=np.maximum(np.maximum(belly,ring),er);under=head*ss(.10,.8,-(N_@N))*.6;belly=np.maximum(belly,under)
    # кожа: ноздря, губы, веки, глаз; копыто отдельно по высоте
    nd=np.linalg.norm((P-H(.503,-.064,.050))*[1.2,1,1],axis=1);lip=np.abs(h+.109-.004*np.sin(s*40))*ss(.44,.47,s);skin=np.maximum((1-ss(.016,.032,nd)),head*ss(.47,.50,s)*(1-ss(.004,.016,lip))*.9);skin=np.maximum(skin,head*ss(.535,.575,s)*.7)
    lid=1-ss(.0228,.0315,np.sqrt(((P-EL)@D/1.12)**2+((P-EL)@N/.82)**2));skin=np.maximum(skin,lid*.95);hoof=1-ss(.082,.094,y+.25*(z-np.where(z>0,.60,-.585)));skin=np.maximum(skin,hoof*.55)
    return pts,stripe,belly,np.clip(skin,0,1)
def bake(V,T,S,c,ear=None,quick=False):
    """V,T — половина (x>=0); ear — признак треугольников уха (по ним рельеф не ищем)"""
    vm,I,uv=unwrap(bake.warp(V) if hasattr(bake,'warp') else V,T,S,pad=max(3,S//220));Nw=weld_normals(V,T)[vm];Q=V[vm];SS=S;tid=np.full((SS,SS),-1,np.int64);ba=np.zeros((SS,SS));bb=np.zeros((SS,SS));uvrast(uv.astype(float),I,SS,tid,ba,bb);m=tid>=0;tt=I[tid[m]];a,b=ba[m][:,None],bb[m][:,None];cc=1-a-b
    P=Q[tt[:,0]]*a+Q[tt[:,1]]*b+Q[tt[:,2]]*cc;n=Nw[tt[:,0]]*a+Nw[tt[:,1]]*b+Nw[tt[:,2]]*cc;n/=np.linalg.norm(n,axis=1)[:,None]
    isear=np.zeros(m.sum(),bool) if ear is None else ear[tid[m]]
    X=P.copy();G=n.copy();k=~isear;X[k]=project(c,P[k],n[k]);hd=X[:,2]>1.05;g=np.where(hd[:,None],c.grad(X,7e-4),0);bd=k&~hd;g[bd]=c.grad(X[bd],2.2e-3);g/=np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None];ok=k&((g*n).sum(1)>.05);G[ok]=g[ok]
    ao=np.ones(len(X));ao[k]=sky(c,X[k],G[k],8 if quick else 30);
    if isear.any():ao[isear]=np.clip(.35+.65*ss(1.86,1.99,X[isear][:,1]),0,1)*.95
    # шерсть
    p0,p1,p2=Q[I[:,0]],Q[I[:,1]],Q[I[:,2]];u0,u1,u2=uv[I[:,0]],uv[I[:,1]],uv[I[:,2]];e1,e2=p1-p0,p2-p0;du1,du2=u1-u0,u2-u0;fn=np.cross(e1,e2);A2=(fn**2).sum(1);gu=(np.cross(e2,fn)*-1*du1[:,:1]+np.cross(fn,e1)*-1*du2[:,:1]);
    # градиенты u и v по поверхности
    r1=np.cross(e2,fn)/np.maximum(A2,1e-18)[:,None];r2=np.cross(fn,e1)/np.maximum(A2,1e-18)[:,None];GU=r1*du1[:,:1]+r2*du2[:,:1];GV=r1*du1[:,1:]+r2*du2[:,1:]
    fc=(p0+p1+p2)/3;fN=fn/np.sqrt(np.maximum(A2,1e-18))[:,None];F=flow(fc,fN);FU=(GU*F).sum(1);FV=(GV*F).sum(1);l=np.sqrt(FU**2+FV**2)+1e-9;FU/=l;FV/=l
    rng=np.random.default_rng(5);W1=rng.random((SS,SS));f1=np.zeros((SS,SS));lic(W1,FU,FV,tid,SS,max(4,SS//150),f1);W2=cv2.GaussianBlur(rng.random((SS,SS)),(0,0),SS/560);W2=(W2-W2.mean())/W2.std()*.29+.5;f2=np.zeros((SS,SS));lic(W2,FU,FV,tid,SS,max(5,SS//90),f2)
    nz=lambda q:(q-q[m].mean())/q[m].std();hr=np.where(m,nz(f1)*.88+nz(f2)*.34,0);
    # рельеф прядей
    Hh=np.where(m,hr,0);gx=(np.roll(Hh,-1,1)-np.roll(Hh,1,1))*.5;gy=(np.roll(Hh,-1,0)-np.roll(Hh,1,0))*.5;edge=cv2.erode(m.astype(np.uint8),np.ones((3,3)))>0;gx=np.where(edge,gx,0);gy=np.where(edge,gy,0)
    # перевод нормали в рамку развёртки, как её восстановит шейдер
    ti=tid[m];Tn=GU[ti];Bn=GV[ti];Tn=Tn-(Tn*n).sum(1)[:,None]*n;Bn=Bn-(Bn*n).sum(1)[:,None]*n;L_=np.sqrt(np.maximum((Tn**2).sum(1),(Bn**2).sum(1)))[:,None]+1e-12;Tn/=L_;Bn/=L_
    M=np.stack([Tn,Bn,n],2);co=np.linalg.solve(M,G[:,:,None])[:,:,0];co/=np.linalg.norm(co,axis=1)[:,None]
    pts,stripe,belly,skin=masks(X,G);fur=(1-skin)*(.35+.65*ss(.55,.95,ao));amp=.055;co[:,0]-=gx[m]*amp*fur;co[:,1]-=gy[m]*amp*fur;co/=np.linalg.norm(co,axis=1)[:,None]
    if isear.any():
        ei=getattr(bake,'ear_in',None);inn=ei[tid[m]] if ei is not None else np.zeros(len(X),bool);t_=ss(1.90,2.0,X[:,1]);pts=np.where(isear,np.maximum(.25,t_*.9),pts);skin=np.where(isear,np.where(inn,.35,0),skin);belly=np.where(isear&inn,.6,np.where(isear,0,belly));stripe=np.where(isear,0,stripe)
    pl={};
    def put(name,v,bg):
        im=np.full((SS,SS),float(bg));im[m]=v;pl[name]=spread(im,m)
    put('nx',np.clip(co[:,0]*.5+.5,0,1),.5);put('ny',np.clip(co[:,1]*.5+.5,0,1),.5);put('ao',ao,1);put('hair',np.clip(.5+hr[m]*.13,0,1),.5);put('pts',pts,0);put('stripe',stripe,0);put('belly',belly,0);put('skin',skin,0)
    return dict(vm=vm,T=I,uv=uv,V=Q,N=Nw,planes=pl,mask=m)
def spread(im,m,n=24):
    """вокруг выкройки тянем ближайший цвет, чтобы швы не проступали"""
    from scipy import ndimage as nd
    i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);return im[i[0],i[1]]
