# төбет и тазы: подробная глина -> лёгкие сетки с весами, направлением и длиной шерсти, пастью, глазами, языком -> it2.json
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from bas_it import *
from luch import Tree,vnormals,ao
import pyfqmr,xatlas,base64,scipy.sparse as sp,time
from scipy.sparse.csgraph import connected_components as cc
np.seterr(all='ignore')
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
S_=lambda x:ss(-1,1,x)
def lapm(V,T):
    E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=np.vstack([E,E[:,::-1]]);A=sp.csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(V),)*2);A.data[:]=1;return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def along(P,C):
    """проекция на ломаную C: путь вдоль неё и расстояние"""
    best=np.full(len(P),9.);s=np.zeros(len(P));L=0
    for k,(a,b) in enumerate(zip(C[:-1],C[1:])):
        d=b-a;l=np.linalg.norm(d);t=(P-a)@d/l/l;t=np.clip(t,-9 if k==0 else 0,9 if k==len(C)-2 else 1);q=np.linalg.norm(P-a-np.clip(t,0,1)[:,None]*d,axis=1);m=q<best;best[m]=q[m];s[m]=L+t[m]*l;L+=l
    return s,best
def grow(T,mask,seed):
    n=len(mask);E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=E[mask[E[:,0]]&mask[E[:,1]]];G=sp.csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n));_,l=cc(G,directed=False);ok=np.unique(l[seed&mask]);return mask&np.isin(l,ok)
def part(s,knots,w):
    a=np.array([np.ones(len(s))]+[S_((s-k)/v) for k,v in zip(knots[1:],w[1:])]+[np.zeros(len(s))]);return a[:-1]-a[1:]
# мерки: во сколько раз собака больше кошки; плоскость «голова — шея»; губы
GG=dict(tobet=3.02,tazy=2.81);CUT=dict(tobet=(.618,.786,.046,.034),tazy=(.60,.80,.034,.020))
class Dog:
    def __init__(s,K):
        s.K=K;s.P=PV[K].copy();s.P[:,0]=np.where(np.abs(s.P[:,0])<.004,0,s.P[:,0]);s.h=HO[K].copy();s.P[ID['Jaw2']]=s.h+J_[K];e=V(.080,.050,.002) if K=='tobet' else V(.046,.036,-.002);s.P[ID['ear1_L']]=s.h+e;s.P[ID['ear1_R']]=s.h+e*[-1,1,1];s.g=GG[K];s.p=lambda n:s.P[ID[n]]
    def close(s,V,w,sg=-1):
        """челюсть на место: слеплена открытой"""
        q=V-s.P[ID['Jaw2']];a=sg*TH*w;c_,n_=np.cos(a),np.sin(a);return np.c_[V[:,0],q[:,1]*c_-q[:,2]*n_+s.P[ID['Jaw2']][1],q[:,1]*n_+q[:,2]*c_+s.P[ID['Jaw2']][2]]
def clay(D):
    K=D.K;c=globals()[K]() if K in globals() else None;h=.0026 if K=='tobet' else .0019;V_,T=c.mesh(*BOX[K],h);H=V_-D.h
    # что куда: челюсть, полость рта, губы
    fu=c.sub(['u','e']).f(V_);ea=ss(-.003,.008,c.sub('u').f(V_)-c.sub('e').f(V_));fj=c.sub(['j']).f(V_);hl=Clay();q=c.sub(['h','hj'],1);hf=q.f(V_);w=ss(-.014,.014,fu-fj) if K=='tobet' else ss(-.008,.008,fu-fj);w*=ss(.020,.070,H[:,2]) if K=='tobet' else ss(.012,.055,H[:,2]);w=np.where(H[:,2]<.0,0,w)
    md=ss(.0022,.0004,np.abs(hf))*(H[:,2]>.03);lip=ss(.0165 if K=='tobet' else .0080,.0070 if K=='tobet' else .0034,hf)*(H[:,2]>.05)
    A=lapm(V_,T)
    for _ in range(14 if K=='tobet' else 10):w=.5*w+.5*(A@w)
    w=np.where(fj<fu-.004,np.maximum(w,ss(.030,.062,H[:,2]) if K=='tobet' else ss(.016,.042,H[:,2])),w);
    for _ in range(4):w=.5*w+.5*(A@w)
    # тело разглаживаем, лицо и лапы бережём
    keep=np.maximum(ss(-.02,.04,H[:,2])*ss(-.16,-.11,H[:,1]),ss(.075,.045,V_[:,1]));k=(1-keep)[:,None];P=V_.copy()
    for i in range(50):
        for l in(.5,-.52):P=P+l*k*(A@P-P)
    for i in range(3):P=P+.5*(1-k)*(1-ss(.0,1.,md))[:,None]*(A@P-P)*(np.linalg.norm((np.abs(H)*[1,0,0]+H*[0,1,1])-EYE[K]['c'],axis=1)[:,None]>.0) if i<2 else P
    return P,T,w,md,lip,hf,ea
def weights(D,V,T,jw,ea):
    g=D.g;p=D.p;n=len(V);W=np.zeros((n,len(NM)));x=np.abs(V[:,0]);sg=V[:,0]>=0;y,z=V[:,1],V[:,2];H=V-D.h;L=np.linalg.norm
    C=[p('wolfhound'),p('spine1'),p('spine2'),p('Neck1'),p('Neck2'),p('Neck3'),p('Head')];s,_=along(V,C);K=np.r_[0,np.cumsum([L(b-a) for a,b in zip(C[:-1],C[1:])])];w=part(s,K,np.array([.02,.020,.045,.022,.014,.013,.012])*g)
    for k,nm in enumerate(('wolfhound','spine1','spine2','Neck1','Neck2','Neck3','Head')):W[:,ID[nm]]=w[k]
    a,b,c0,bl=CUT[D.K];hd=ss(-bl,bl,a*H[:,1]+b*H[:,2]+c0)*ss(-.20,-.12,H[:,1]);W*=(1-hd)[:,None];W[:,ID['Head']]+=hd
    def limb(names,m,knots,wd):
        for sd,q in(('_L',sg),('_R',~sg)):
            a=part(-y,[-k for k in knots],wd)
            for k,nm in enumerate(names):W[q,ID[nm+sd]]+=(a[k]*m)[q]
    # передняя лапа
    F=[p(n_+'_L') for n_ in('FrontToe','FrontLeg3','FrontLeg2','FrontLeg1')];ys=[q[1] for q in F];ax=np.interp(y,ys+[ys[3]+.11*1],[q[2] for q in F]+[F[3][2]-.06]);r=np.interp(y,[.03*g,.12*g,.17*g,.20*g],np.array([.018,.021,.030,.036])*g);e1,e2=ys[2],ys[3]
    m=ss(e2+.020*g,e2-.022*g,y)*np.where(y<e1-.034*g,1,1-ss(.75,1.40,np.abs(z-ax)/r))*np.where(y<e1+.010*g,1,ss(.006*g,.019*g,x))*(z>.02);W*=(1-m)[:,None];limb(['FrontLeg1','FrontLeg2','FrontLeg3','FrontToe'],m,[e2,e1,ys[1],ys[0]+.003*g],np.array([.02,.016,.010,.006])*g)
    c_=p('FrontShoulder_L');sh=ss(.055*g,.018*g,np.hypot((y-c_[1]+.006*g)*.9,z-c_[2]))*ss(.010*g,.024*g,x)*(1-m)*.55
    for sd,q in(('_L',sg),('_R',~sg)):W[q]*=(1-sh[q])[:,None];W[q,ID['FrontShoulder'+sd]]+=sh[q]
    # задняя лапа и хвост
    B=[p(n_+'_L') for n_ in('BackToe','BackLeg3','BackLeg2','BackLeg1')];ys=[q[1] for q in B];hp=ys[3];ax=np.interp(y,ys,[q[2] for q in B]);r=np.interp(y,[.02*g,.06*g,.11*g,.15*g,.20*g],np.array([.024,.021,.032,.044,.043])*g)
    tl,dt=along(V,[p('Tail1')+np.array([0,.010,.010])*g]+[p('Tail%d'%i) for i in(1,2,3,4,5)]+[np.array([0,.155,-.545]) if D.K=='tobet' else np.array([0,.165,-.505])]);rt=.0155*g if D.K=='tobet' else .0092*g;t1=p('Tail1');tail=(dt<np.maximum(rt,np.interp(tl,[0,.06,.12],[.056,.050,rt] if D.K=='tobet' else [.030,.027,rt])))&(x<rt*1.15)&(z<t1[2]+.022)&((y<t1[1]-.02)|(z<t1[2]-.012));tail=grow(T,tail,(y<p('Tail5')[1]+.03)&(dt<.03));print(D.K,'хвост',int(tail.sum()),flush=True)
    m=ss(hp+.015*g,hp-.036*g,y)*np.where(y<ys[1]+.034*g,1,1-ss(.62,1.55,np.abs(z-ax)/r))*np.where(y<ys[2]+.018*g,1,ss(.004*g,.017*g,x))*(z<-.02*g);m=np.where(tail,0,m);W*=(1-m)[:,None];limb(['BackLeg1','BackLeg2','BackLeg3','BackToe'],m,[hp,ys[2],ys[1],ys[0]+.004*g],np.array([.02,.020,.011,.006])*g)
    kn=np.r_[0,np.cumsum([L(p('Tail%d'%(i+1))-p('Tail%d'%i)) for i in(1,2,3,4)])]+L(np.array([0,.010,.010])*g);tw=np.where(tail,ss(-.004*g,.016*g,tl),0);W*=(1-tw)[:,None];a=part(tl,np.r_[kn],np.array([.01,.014,.022,.022,.022])*g)
    for k in range(5):W[:,ID['Tail%d'%(k+1)]]+=a[k]*tw
    # уши: висячая часть и основание
    e=ea*(H[:,1]>-.12)*(H[:,1]<.09)
    for nm,q in(('ear1_L',sg),('ear1_R',~sg)):W[q]*=(1-e[q])[:,None];W[q,ID[nm]]+=e[q]
    A=lapm(V,T)
    for _ in range(60):W=.5*W+.5*(A@W)
    # челюсть — жёстко, поверх всего
    W*=(1-jw)[:,None];W[:,ID['Jaw2']]+=jw;W=np.maximum(W,0);return W/W.sum(1)[:,None],tail,e,hd
def comb(D,V,T,N,tail,ear,hd,jw,md,lip):
    """куда лежит шерсть и какой она длины, метры"""
    K=D.K;g=D.g;x,y,z=V.T;ax=np.abs(x);H=V-D.h;n=len(V);tb=K=='tobet';Dd=np.tile([0,-.28,-1.],(n,1));nose=np.array([0,.008,.222]) if tb else np.array([0,-.005,.214]);p=D.p
    f=H-nose;f/=np.maximum(np.linalg.norm(f,axis=1),1e-6)[:,None];f[:,1]-=.30*ss(.01,-.05,H[:,1]);Dd=Dd*(1-hd)[:,None]+f*hd[:,None]
    Dd=Dd*(1-ear)[:,None]+np.array([0,-1,.12])*ear[:,None];el=p('FrontLeg2_L')[1];hk=p('BackLeg3_L')[1];lg=np.where(z>0,ss(el+.16,el+.02,y),ss(el+.20,el-.02,y))*ss(-.16,-.24,H[:,1]);lg=lg*np.where(y>el-.02,ss(.045,.075,ax) if tb else ss(.030,.050,ax),1);Dd=Dd*(1-lg)[:,None]+np.array([0,-1.,-.16])*lg[:,None]
    pw=ss(.075,.045,y) if tb else ss(.055,.034,y);Dd=Dd*(1-pw)[:,None]+np.array([0,-.5,.9])*pw[:,None];ch=ss(.20,.30,z)*ss(.72,.62,y)*(1-hd)*(1-lg);Dd=Dd*(1-ch)[:,None]+np.array([0,-1,-.15])*ch[:,None]
    th=ss(-.34,-.42,z)*ss(hk+.06,hk+.16,y)*ss(.66,.56,y)*(~tail);Dd=Dd*(1-th)[:,None]+np.array([0,-1.,-.55])*th[:,None];C=[p('Tail%d'%i) for i in(1,2,3,4,5)]+[np.array([0,.155,-.545])];tv=np.zeros((n,3));tl,_=along(V,C);k=np.clip(np.searchsorted(np.cumsum([np.linalg.norm(b-a) for a,b in zip(C[:-1],C[1:])]),tl),0,4);tv=np.array([(b-a)/np.linalg.norm(b-a) for a,b in zip(C[:-1],C[1:])])[k];Dd=np.where(tail[:,None],tv,Dd)
    A=lapm(V,T)
    for _ in range(40):Dd=.5*Dd+.5*(A@Dd)
    Dd=Dd-(Dd*N).sum(1)[:,None]*N;Dd/=np.maximum(np.linalg.norm(Dd,axis=1),1e-6)[:,None]
    if tb: # двойная шуба: грива, штаны, хвост; морда и ноги спереди короткие
        L=np.full(n,.040);L=np.where(y>.69,.044,L);L=L+.014*ss(.50,.42,y)*(np.abs(z)<.34);nk=ss(.12,.24,z)*(1-hd);L=L*(1-nk)+.062*nk;L=L+.016*th;L=np.maximum(L,0)
        L=L*(1-.50*ss(.56,.42,y)*ss(.10,.24,z)*(1-hd));fr=np.clip(N[:,2],0,1);leg=np.interp(y,[.05,.10,.20,.30,el+.06],[.011,.014,.016,.020,.032])+np.where(N[:,2]<-.2,np.interp(y,[.10,.20,.34],[.002,.014,.026]),0);L=L*(1-lg)+leg*lg;L=L*(1-pw)+.0085*pw;u=np.clip(tl/.50,0,1);L=np.where(tail,.055+.050*np.sin(np.pi*np.clip(.16+u*.84,0,1))**.8,L)
        zf=H[:,2];fl=np.interp(zf,[-.09,-.02,.05,.10,.14,.22],[.034,.022,.015,.011,.0075,.0045]);ck=ss(.055,.080,ax)*ss(.02,-.04,H[:,1])*ss(.085,.03,zf);fl=fl+.020*ck;un=ss(-.070,-.100,H[:,1])*ss(.10,.02,zf);fl=fl+.018*un;L=L*(1-hd)+fl*hd;L=L*(1-ear)+.012*ear;L=L*(1-jw)+np.interp(zf,[.05,.12,.20],[.014,.010,.0065])*jw
        er,nr=(.0100,.0185),(.0205,.0265);nc=np.array([0,.0085,.2130])
    else: # гладкая короткая, бурки на ушах, подвес на хвосте, очёсы сзади на ногах
        L=np.full(n,.0085);L=L+.004*ss(.50,.44,y)*(np.abs(z)<.2);L=L+.010*th;L=np.where(ch>.3,.011,L);bk=np.clip(-N[:,2],0,1);L=L*(1-lg)+(np.interp(y,[.05,.15,.33],[.0055,.0058,.0070])+bk**2*np.interp(y,[.10,.20,.34],[.0,.010,.014]))*lg;L=L*(1-pw)+.0055*pw;u=np.clip(tl/.48,0,1);L=np.where(tail,.0085+.034*np.sin(np.pi*np.clip(.10+u*.86,0,1))*np.clip(.35-.9*N[:,2],.12,1),L)
        zf=H[:,2];fl=np.interp(zf,[-.06,.0,.06,.12,.21],[.0090,.0070,.0055,.0042,.0030]);L=L*(1-hd)+fl*hd;dn=ss(.02,-.060,H[:,1]);L=L*(1-ear)+(.016+.030*dn)*ear;L=L*(1-jw)+.0042*jw;er,nr=(.0095,.0165),(.0112,.0150);nc=np.array([0,-.0055,.2080])
    d=np.linalg.norm(np.abs(V*[1,0,0])+H*[0,1,1]-EYE[K]['c'],axis=1);L*=ss(er[0],er[1],d)*.92+.08;ns=ss(nr[1],nr[0],np.linalg.norm((H-nc)*[1,1.25,1.25],axis=1));L*=1-ns;L*=1-.55*lip
    for _ in range(8):L=.5*L+.5*(A@L)
    L*=1-ss(.1,.6,md);L=np.where(ns>.6,0,L);return Dd,L,ns
def thinner(D,V,T,n,headk):
    """голове — больше граней: на время упрощения она раздута"""
    H=V-D.h;s=1+(headk-1)*ss(.80,.12,np.linalg.norm(H,axis=1));Q=D.h+H*s[:,None];v,f=Q*100,T
    for a in(6,8,8):
        if len(f)<=n*1.05:break
        m=pyfqmr.Simplify();m.setMesh(np.array(v,np.float64),np.array(f,np.int32));m.simplify_mesh(target_count=n,aggressiveness=a,max_iterations=180,preserve_border=False,verbose=False);v,f,_=m.getMesh()
    v=np.array(v)/100;f=np.array(f).astype(np.int64);ar=np.linalg.norm(np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]]),axis=1);ok=np.nonzero(ar>1e-10)[0];t=Tree(Q*100,T[ok]);_,i,a,b=t.near(v*100);return f,(ok[i],a,b)
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def top4(W):
    o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1);w=w/w.sum(1)[:,None];w[w<.03]=0;w/=w.sum(1)[:,None];x=np.floor(w*255+.5).astype(int);x[:,0]+=255-x.sum(1);return o.astype(np.uint8),x.astype(np.uint8)
def unwrap(V,T,tpu):
    a=xatlas.Atlas();a.add_mesh(V.astype(np.float32),T.astype(np.uint32));co=xatlas.ChartOptions();co.max_cost=8.;co.normal_deviation_weight=.6;co.normal_seam_weight=.3;po=xatlas.PackOptions();po.texels_per_unit=tpu;po.padding=2;po.resolution=0;a.generate(co,po);vm,I,uv=a[0];return vm.astype(int),I.astype(int),uv*[a.width,a.height]/tpu
def eyes(D,seg):
    V=[];U=[];T=[];N=[];nb=seg;na=7;e=EYE[D.K]
    for s in(1,-1):
        o=len(V);ax=e['ax']*[s,1,1];ax=ax/np.linalg.norm(ax);u=np.cross([0,1,0],ax);u/=np.linalg.norm(u);v=np.cross(ax,u);c=e['c']*[s,1,1]+D.h;r=e['r'];V.append(c+ax*r);N.append(ax);U.append((.5+(0 if s>0 else 1),.5))
        for i in range(1,na+1):
            a=i/na*1.25
            for j in range(nb):t=2*np.pi*j/nb;d=ax*np.cos(a)+(u*np.cos(t)+v*np.sin(t))*np.sin(a);V.append(c+d*r);N.append(d);U.append((.5+.5*np.sin(a)*np.cos(t)+(0 if s>0 else 1),.5+.5*np.sin(a)*np.sin(t)))
        for j in range(nb):T.append((o,o+1+j,o+1+(j+1)%nb))
        for i in range(1,na):
            for j in range(nb):a=o+1+(i-1)*nb+j;b=o+1+(i-1)*nb+(j+1)%nb;T+=[(a,a+nb,b+nb),(a,b+nb,b)]
    return np.array(V),np.array(N),np.array(U)*[.5,1],np.array(T)
def tongue(D):
    """язык в ложе; D — куда вываливается, когда жарко: через нижние резцы и вниз"""
    tb=D.K=='tobet';A=np.array([(-.036,.055),(-.037,.080),(-.038,.105),(-.038,.130),(-.0370,.152),(-.0360,.170),(-.0350,.183),(-.0345,.190)] if tb else [(-.019,.045),(-.0195,.070),(-.0200,.095),(-.0198,.118),(-.0192,.138),(-.0186,.154),(-.0180,.166),(-.0176,.172)]);B=np.array([(-.035,.060),(-.033,.095),(-.030,.130),(-.0265,.165),(-.0250,.194),(-.0330,.213),(-.0530,.221),(-.0760,.220)] if tb else [(-.018,.050),(-.0180,.085),(-.0165,.120),(-.0145,.150),(-.0135,.172),(-.0175,.184),(-.0270,.190),(-.0385,.1895)]);hw=np.array([.020,.024,.0265,.0270,.0265,.0255,.0235,.0180])*(1 if tb else .47);th=np.array([.006,.0065,.006,.0055,.0050,.0045,.0042,.0036])*(1 if tb else .62);n=len(A);k=12;V=[];U=[];Dv=[];T=[]
    def ring(C,i):
        d=C[min(n-1,i+1)]-C[max(0,i-1)];d/=np.linalg.norm(d);up=np.array([d[1],-d[0]]);o=[]
        for j_ in range(k):a=2*np.pi*j_/k;q=th[i]*np.sin(a)*(1-.5*np.exp(-(np.cos(a)/.30)**2)*(np.sin(a)>0))+.18*hw[i]*np.cos(a)**2;o.append((hw[i]*np.cos(a),C[i][0]+up[0]*q,C[i][1]+up[1]*q))
        return np.array(o)
    for i in range(n):
        p,q=ring(A,i),ring(B,i);V+=list(p);Dv+=list(q-p);U+=[(i/(n-1),.5+.5*np.cos(2*np.pi*j_/k)) for j_ in range(k)]
    for i in range(n-1):
        for j_ in range(k):a=i*k+j_;b=i*k+(j_+1)%k;T+=[(a,b,b+k),(a,b+k,a+k)]
    o=len(V);e=.55*hw[-1];V.append(np.array([0,A[-1][0],A[-1][1]+e]));Dv.append(np.array([0,B[-1][0]-e,B[-1][1]-.002])-V[-1]);U.append((1,.5));T+=[((n-1)*k+j_,(n-1)*k+(j_+1)%k,o) for j_ in range(k)];V=np.array(V)+D.h;T=np.array(T);return V,vnormals(V,T),np.array(U),T,np.array(Dv)
def teeth(D):
    """клыки и резцы: сверху на черепе, снизу на челюсти"""
    tb=D.K=='tobet';q=1 if tb else .46;V=[];T=[];J=[]
    def cone(p,d,l,r,jw,k=6):
        o=len(V);p=np.array(p,float);d=np.array(d,float);d/=np.linalg.norm(d);a=np.cross(d,[0,0,1.]);a/=np.linalg.norm(a);b=np.cross(d,a)
        for s_,t in((1,0),(.72,.5)):
            for j in range(k):an=2*np.pi*j/k;V.append(p+d*l*t+(a*np.cos(an)+b*np.sin(an))*r*s_);J.append(jw)
        V.append(p+d*l-np.array([0,0,l*.12]));J.append(jw)
        for j in range(k):j2=(j+1)%k;T.extend([(o+j,o+j2,o+k+j2),(o+j,o+k+j2,o+k+j),(o+k+j,o+k+j2,o+2*k)])
    U=dict(tobet=(-.026,.187,-.0385,.178),tazy=(-.0165,.180,-.0195,.170))[D.K]
    for s in(1,-1):
        cone((s*.0235*q,U[0]+.006*q,U[1]),(s*.10,-1,.08),.0200*q,.0046*q,0);cone((s*.0190*q,U[2]-.004*q,U[3]),(s*.16,1,.10),.0170*q,.0042*q,1)
        for i in range(3):cone((s*(.0035+.0060*i)*q,U[0]+.004*q,U[1]+(.0150-.0022*i*i*.9)*q),(0,-1,.1),.0072*q,.0030*q,0,4);cone((s*(.0030+.0048*i)*q,U[2]-.002*q,U[3]+(.0120-.0020*i*i*.9)*q),(0,1,.15),.0060*q,.0027*q,1,4)
        for i in range(3):cone((s*(.0270+.0025*i)*q,U[0]+.006*q,U[1]-(.020+.016*i)*q),(0,-1,0),.0080*q,.0062*q,0,4);cone((s*(.0225+.0028*i)*q,U[2]-.002*q,U[3]-(.018+.016*i)*q),(0,1,0),.0072*q,.0060*q,1,4)
    V=np.array(V)+D.h;T=np.array(T);return V,vnormals(V,T),T,np.array(J)
LM=.100 # самая длинная шерсть в записи
def make(K,lods):
    t0=time.time();D=Dog(K);import bas_it;globals().setdefault(K,getattr(bas_it,K));V,T,jw,md,lip,hf,ea=clay(D);Vo=V.copy();V=D.close(V,jw,-1.05);N=vnormals(V,T);W,tail,ear,hd=weights(D,V,T,jw,ea);Dd,L,ns=comb(D,V,T,N,tail,ear,hd,jw,md,lip);print(K,'глина',len(T),round(time.time()-t0,1),flush=True);rig=Tree(V,T);out=dict(pivot=np.round(D.P,4).ravel().tolist(),eye=[round(float(v),4) for v in D.h+EYE[K]['c']],lod=[]);hi=None;one=lambda nm,k:np.tile(np.eye(len(NM))[ID[nm]],(k,1))
    for li,(n,hk) in enumerate(lods):
        f,(i,a,b)=thinner(D,Vo,T,n,hk);at=lambda X:rig.at(i,a,b,X);P=at(V);Nn=vnormals(P,f);vm,I,uv=unwrap(P,f,1350.);M=at(N);M/=np.linalg.norm(M,axis=1)[:,None];mix=.5*Nn+.5*M;mix/=np.linalg.norm(mix,axis=1)[:,None];c1=lambda q:at(np.asarray(q,float)[:,None])[:,0];Wl=at(W);Dl=at(Dd);Dl/=np.linalg.norm(Dl,axis=1)[:,None];Ll=c1(L);O=ao(P,mix,[Tree(P,f)],60,.30,0.);O=np.maximum(O,.62*ss(.13,.09,P[:,1]));mo,li_,er,no=c1(md),c1(lip),c1(ear),c1(ns)
        z0=np.zeros(len(vm));parts=[(P[vm],mix[vm],Dl[vm],Ll[vm],O[vm],uv,Wl[vm],z0,I,er[vm],mo[vm],(li_*.5)[vm])]
        ve,ne,ue,te=eyes(D,14 if li==0 else 10 if li==1 else 6);k=len(ve);z=np.zeros(k);parts.append((ve,ne,ne*0+[0,0,1],z,z+1,ue,one('Head',k),z+1,te,z,z,z))
        if li<2:
            vt,nt,ut,tt,dt=tongue(D);k=len(vt);z=np.zeros(k);l=np.linalg.norm(dt,axis=1);parts.append((vt,nt,dt/np.maximum(l,1e-9)[:,None],l,z+1,ut,one('Jaw2',k),z+5,tt,z,z,z));vz,nz_,tz,jz=teeth(D);k=len(vz);z=np.zeros(k);parts.append((vz,nz_,nz_*0+[0,0,1],z,z+1,np.zeros((k,2)),np.where(jz[:,None]>0,one('Jaw2',k),one('Head',k)),z+6,tz,z,z,z))
        o=0;TT=[]
        for q in parts:TT.append(q[8]+o);o+=len(q[0])
        nb=len(parts[0][8]);P_,N_,D_,L_,O_,U_,W_,M_=[np.concatenate([q[j] for q in parts]) for j in range(8)];EW,X1,X2=[np.concatenate([q[j] for q in parts]) for j in(9,10,11)];TT=np.vstack(TT);bo,bw=top4(W_);s8=lambda v:np.round(np.clip(v,-1,1)*127).astype(np.int8);u8=lambda v:np.round(np.clip(v,0,1)*255).astype(np.uint8)
        out['lod'].append(dict(n=len(P_),body=nb*3,us=8,P=b64(np.round(P_*30000).astype('<i2').T.copy()),N=b64(s8(N_).T.copy()),D=b64(s8(D_).T.copy()),E=b64(np.c_[u8(L_/LM),u8(O_),M_.astype(np.uint8),u8(EW)].T.copy()),X=b64(np.c_[u8(X1),u8(X2)].T.copy()),U=b64(np.round(np.clip(U_/8,0,1)*65535).astype('<u2').T.copy()),B=b64(bo.T.copy()),W=b64(bw.T.copy()),I=b64(TT.astype('<u2'))));print('  лёгкая',n,'граней',len(TT),'точек',len(P_),'лист, м',U_[:len(parts[0][0])].max(0).round(2),round(time.time()-t0,1),flush=True)
        if li==0:hi=(P,f,mix,Ll,O,Dl,mo,li_,no,parts)
    return out,hi
if __name__=='__main__':
    R={}
    for K in('tobet','tazy'):
        R[K],hi=make(K,((9000,1.9),(3000,1.7),(900,1.5)) if K=='tobet' else ((7500,2.1),(2600,1.9),(800,1.6)));P,f,Nn,Ll,O,Dl,mo,li_,no,parts=hi;col=np.c_[Ll/(.07 if K=='tobet' else .035),O,np.maximum(mo,no)];D=Dog(K);h=D.h;VV=[P];TT=[f];CC=[col];o=len(P)
        for q,c in zip(parts[1:],((.1,.06,.04),(.8,.3,.3),(.95,.93,.85))):VV.append(q[0]);TT.append(q[8]+o);CC.append(np.tile(c,(len(q[0]),1)));o+=len(q[0])
        V2,T2,C2=np.vstack(VV),np.vstack(TT),np.vstack(CC);I=[view(V2,T2,e,t,fv,640,520,col=C2) for e,t,fv in(((2.9,.8,.15),(0,.45,.03),24),((1.9,.9,2.3),(0,.48,.05),24),((.85,h[1]+.10,h[2]+.45),(0,h[1]-.01,h[2]+.07),26))];cv2.imwrite(f'pre/jun_{K}.jpg',sheet(I,3),[1,90])
    json.dump(R,open('it2.json','w'),separators=(',',':'));import gzip;s=json.dumps(R,separators=(',',':'));print('it2.json',len(s)//1024,'КБ, сжатый',len(gzip.compress(s.encode()))//1024)
