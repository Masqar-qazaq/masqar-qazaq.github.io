# развёртка, маски окраса, клочья шерсти, движения — и всё в it.json
from ittor2 import *
from it import retarget,WOLF
from vyvoz import mesh as mesh64,quat,b64
from geo import pack_sheet
import tex,json,base64,os
from PIL import Image
Z=dict(tobet=(-.60,.69,1.30),tazy=(-.53,.64,1.20),mysyq=(-.205,.235,.45)) # от хвоста до носа и сколько метров в клетке листа
N_=256
def uv_side(breed,P):z0,_,L=Z[breed];return np.c_[.012+(P[:,2]-z0)/L*.976,.010+P[:,1]/L*.976]
def islands(breed,r,m):
    """вторая жизнь точек на швах: ухо, хвост и пасть лежат на листе отдельно"""
    P,T,W=m['P'],m['T'],m['W'];H=r.pivot[ID['Head']];g=dict(tobet=1.,tazy=.92,mysyq=.42)[breed];Nn=normals(P,T);E_={ID['ear1_L'],ID['ear1_R']};ear=np.array([sum(x for j,x in w if j in E_) for w in W]);jaw=np.array([sum(x for j,x in w if j==ID['Jaw2']) for w in W])
    a,b_,c=P[T[:,0]],P[T[:,1]],P[T[:,2]];n=np.cross(b_-a,c-a);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;q=(a+b_+c)/3-H;I=m['isl'][T[:,0]].copy();J=jaw_line(breed,H);zb,zf=J[0][2]-H[2],J[-1][2]-H[2];w_=dict(tobet=.034,tazy=.0125,mysyq=.0095)[breed]
    I[(ear[T].mean(1)>.55)&(I==0)]=1;isj=jaw[T].mean(1)>.6;I[isj&(n[:,1]>.55)]=3
    yj=np.interp(q[:,2],[p[2]-H[2] for p in J],[p[1]-H[1] for p in J]);I[(I==0)&~isj&(n[:,1]<-.45)&(np.abs(q[:,0])<w_)&(q[:,2]>zb+.012*g)&(q[:,2]<zf+.014*g)&(np.abs(q[:,1]-yj)<.05*g)]=3
    key={};V_=[];K=[];O=[]
    for t,i in zip(T,I):
        o=[]
        for v in t:
            k=(int(v),int(i))
            if k not in key:key[k]=len(V_);V_.append(int(v));K.append(int(i))
            o.append(key[k])
        O.append(o)
    V_=np.array(V_);K=np.array(K);P=P[V_];U=uv_side(breed,P)
    e=K==1
    if e.any():
        q=P[e]-H;s=np.sign(q[:,0]);lo,hi=q.min(0),q.max(0);U[e]=np.c_[.56+(q[:,2]-lo[2])/(hi[2]-lo[2])*.10+np.where(Nn[V_][e][:,0]*s>0,0,.13),.80+(q[:,1]-lo[1])/(hi[1]-lo[1])*.185]
    e=K==3;U[e]=np.c_[.90+(P[e][:,2]-H[2])*.05,.90+P[e][:,0]*.05]
    return dict(P=P,T=np.array(O),W=[W[v] for v in V_],isl=K,UV=U,Nn=Nn[V_])
def tail_uv(m,n,k):
    """хвост: вдоль и вокруг"""
    U=np.zeros((len(m['P']),2));
    for i in range(n):
        for a in range(k):j=i*k+a;U[j]=(.02+.50*i/(n-1),.80+.17*abs(((a/k+.25)%1)*2-1))
    U[n*k]=(.53,.88);return U
def raster(m,S=2):
    n=N_*S;PM=np.zeros((n,n,3));NM=np.zeros((n,n,3));ZB=np.full((n,n),-9.);IM=np.full((n,n),-1)
    for t in m['T']:
        i=m['isl'][t[0]];u=m['UV'][t]*n;p=m['P'][t];q=m['Nn'][t];x0,y0=np.floor(u.min(0)-1).astype(int);x1,y1=np.ceil(u.max(0)+1).astype(int);x0,y0=max(0,x0),max(0,y0);x1,y1=min(n,x1),min(n,y1)
        if x1<=x0 or y1<=y0:continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5);a,b,c=u;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9:continue
        w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;w0=1-w1-w2;e=-.02;ok=(w0>=e)&(w1>=e)&(w2>=e)
        if not ok.any():continue
        pp=w0[...,None]*p[0]+w1[...,None]*p[1]+w2[...,None]*p[2];nn=w0[...,None]*q[0]+w1[...,None]*q[1]+w2[...,None]*q[2];z=np.abs(pp[...,0]) if i==0 else np.zeros_like(X);sl=(slice(y0,y1),slice(x0,x1));bt=ok&(z>ZB[sl]);PM[sl][bt]=pp[bt];NM[sl][bt]=nn[bt];ZB[sl][bt]=z[bt];IM[sl][bt]=i
    return PM,NM,IM
def masks(breed,r,m):
    PM,NM,IM=raster(m);on=IM>=0;P=PM[on];Nn=NM[on];I=IM[on];H=r.pivot[ID['Head']];q=P-H;x=np.abs(q[:,0]);wy=r.pivot[ID['spine2']][1];pv=lambda n:r.pivot[ID[n]];head=ss(.0,.03,q[:,2]+.35*(q[:,1]))
    n1=noise(P*V(.6,1,1),9 if breed!='mysyq' else 26,1);n2=noise(P*V(.6,1,1),30 if breed!='mysyq' else 80,2);R=np.full(len(P),.5)+.035*n1+.030*n2;G=np.zeros(len(P));B=np.zeros(len(P));sk=np.zeros(len(P));e=.012*n1+.007*n2;ball=lambda c,rr,s=.004:1-ss(rr-s,rr+s,np.linalg.norm(np.c_[x-abs(c[0]),q[:,1]-c[1],q[:,2]-c[2]],axis=1)+e*.25)
    front=P[:,2]>0;ax=[]
    if breed=='tobet':
        sk=np.maximum(sk,ball((0,.002,.2145),.0215,.004));lip=np.exp(-((q[:,1]+.0500+.10*np.maximum(0,.09-q[:,2]))/.0050)**2)*ss(.045,.075,q[:,2])*(x>.010);sk=np.maximum(sk,.95*lip);d=np.linalg.norm(np.c_[(q[:,1]-EYE[breed][1])*1.15,q[:,2]-EYE[breed][2]],axis=1)
        B=np.maximum(ss(.075,.150,q[:,2]+e)*ss(-.12,-.05,q[:,1]),(I==1)*1.)*(q[:,2]>-.02);B=np.maximum(B,.8*(1-ss(.016,.030,d))*(x>.02)*(q[:,2]>.05))
        G=np.maximum.reduce([ss(.120,.150,q[:,2]-1.2*q[:,1]*.6+e*1.5)*(q[:,2]>.02),ss(.02,.05,-(P[:,1]-(pv('FrontLeg2_L')[1]-.045))+e*2)*front,ss(.02,.05,-(P[:,1]-(pv('BackLeg2_L')[1]-.105))+e*2)*(~front),ss(.0,.05,(P[:,2]-pv('Neck1')[2]-.040+.35*np.maximum(0,wy-.33-P[:,1]))+e*2)*ss(0,.06,wy-.04-P[:,1])*(q[:,1]<-.10),ss(.20,.65,-Nn[:,1]+e*3)*(P[:,1]>.2)*(P[:,1]<.62)*(np.abs(P[:,2])<.34)])
        t=I==2;G=np.where(t,ss(.70,.80,TU[on]+.03*n2),G)
    if breed=='tazy':
        sk=np.maximum(sk,ball((0,-.0065,.2095),.0125,.003));lip=np.exp(-((q[:,1]+.0135+.055*(q[:,2]-.06))/.0032)**2)*ss(.055,.080,q[:,2])*(x>.003);sk=np.maximum(sk,.95*lip);d=np.linalg.norm(np.c_[(q[:,1]-EYE[breed][1])*1.2,q[:,2]-EYE[breed][2]],axis=1)
        B=np.maximum(ss(.085,.150,q[:,2]+e)*ss(-.10,-.05,q[:,1])*.8,(I==1)*1.)*(q[:,2]>-.02);B=np.maximum(B,.7*(1-ss(.012,.022,d))*(x>.012)*(q[:,2]>.05))
        G=np.maximum.reduce([ball((.0175,.034,.0865),.0070,.002)*(x>.006),ss(.0,.008,-.0035-q[:,1]+(q[:,2]-.10)*.02+e*.5)*ss(.085,.105,q[:,2]),ball((.0330,-.014,.058),.0185),ss(.0,.012,-(q[:,1]+.022)+e*.5)*(q[:,2]>.0)*(q[:,1]>-.10),
            ss(.01,.035,-(P[:,1]-(pv('FrontLeg2_L')[1]-.035))+e*1.5)*front,ss(.01,.035,-(P[:,1]-(pv('BackLeg2_L')[1]-.060)-.25*np.maximum(0,P[:,2]-pv('BackLeg2_L')[2]))+e*1.5)*(~front),ss(.4,.8,-Nn[:,1])*(P[:,1]>.2)*(P[:,1]<.60)*(np.abs(P[:,2])<.30)])
        G=np.where(I==1,0,G);t=I==2;lower=(UVv[on]<.875);G=np.where(t,ss(.18,.30,TU[on]*0+.24+.2*lower),G)
    if breed=='mysyq':
        pink=ball((0,.0000,.0632),.0052,.001);sk=np.maximum(sk,pink);lip=np.exp(-((q[:,1]+.0128+.10*np.maximum(0,q[:,2]-.052))/.0013)**2)*ss(.030,.038,q[:,2]);sk=np.maximum(sk,.8*lip)
        e=.004*n1+.002*n2;G=np.maximum.reduce([1-ss(.0165,.0215,np.linalg.norm(np.c_[x*.9,q[:,1]+.0125,q[:,2]-.0560],axis=1)+e*.6),ss(.0,.010,-(q[:,1]+.0150)+e)*(q[:,2]>-.02)*(q[:,1]>-.09),ss(.0,.014,P[:,2]-pv('Neck1')[2]-.010+e*1.5)*ss(0,.02,wy-.012-P[:,1])*(q[:,1]<-.02),ss(.30,.65,-Nn[:,1]+e*8)*(P[:,1]>.08)*(P[:,1]<.21),ss(.0,.010,-(P[:,1]-.034)+e)*front,ss(.0,.010,-(P[:,1]-.050)+e)*(~front)])
        wob=.0045*n1;side=ss(.105,.150,P[:,1]);band=lambda a,f,w:ss(1-w,1-w*.45,np.cos(2*np.pi*(a+wob*1.7)*f)+.28*n2);B=np.maximum.reduce([band(P[:,2]+.10*(P[:,1]-.2)**1,1/.031,.75)*side*(np.abs(P[:,2])<.17)*(q[:,2]<-.02),ss(.004,.0,wy+.012-P[:,1])*(q[:,2]<-.03),band(P[:,1],1/.026,.62)*(1-side)*(P[:,1]>.03),band(q[:,1]-.45*(q[:,2]-.02)+.004,1/.0135,.55)*(q[:,2]>-.01)*(q[:,2]<.030)*(x>.018),(I==1)*.35])
        t=I==2;B=np.where(t,np.maximum(ss(.35,.6,np.cos(2*np.pi*TU[on]*7.5)),ss(.90,.94,TU[on])),B);G=np.where(t,0,G)
        tp=(q[:,2]>.0)&(q[:,1]>.030)&(I==0);B=np.where(tp,np.maximum(B*.4,ss(.2,.7,np.cos(2*np.pi*x/.0155))*ss(.030,.036,q[:,1])),B)
        inn=(I==1)&(UVu[on]<.68)&(Nn[:,2]>.0);R=np.where(inn,.62,R);G=np.where(inn,.55,G);B=np.where(inn,.0,B)
    mo=I==3;B=np.clip(B,0,1)*.42*(1-np.clip(G,0,1)*(.0 if breed=='tobet' else .85));B=np.maximum(B,sk);R=np.where(sk>.5,np.where((breed=='mysyq')&(np.linalg.norm(q-V(0,0,.0632),axis=1)<.0056),.95,.10),R);R=np.where(mo,.93,R);B=np.where(mo,1,B);G=np.where(mo,0,G)
    out=np.zeros(IM.shape+(3,));out[on]=np.clip(np.c_[R,np.clip(G,0,1),B],0,1);i=nd.distance_transform_edt(~on,return_distances=False,return_indices=True);out=out[i[0],i[1]]
    far=nd.distance_transform_edt(~on)>14;out[far]=(.5,0,0);n=N_;out=out[::-1].reshape(n,2,n,2,3).mean((1,3));masks.G[breed]=out[...,1];return out
masks.G={}
EYE=dict(tobet=(.0405,.0320,.1240),tazy=(.0262,.0190,.0900),mysyq=(.0178,.0085,.0495))
EDIR=dict(tobet=(.66,.10,.75),tazy=(.80,.10,.60),mysyq=(.36,.05,.93)) # куда смотрит глаз
NOSE=dict(tobet=(.0030,.2170,.0205),tazy=(-.0060,.2115,.0125),mysyq=(.0002,.0645,.0048))
def eye_at(breed,r,m):
    '''точка кожи, где глаз: луч снаружи внутрь'''
    H=r.pivot[ID['Head']];d=V(*EDIR[breed]);d/=np.linalg.norm(d);c=H+V(*EYE[breed]);h=tree(m['P'],m['T']).ray_cast(V3(c+d*.06),V3(-d),.12)[0];return np.array(h) if h is not None else c,d
# клочья шерсти -----------------------------------------------------------
def scatter(P,ok,gap,rng):
    i=np.nonzero(ok)[0];rng.shuffle(i);o=[]
    for j in i:
        if all(((P[j]-P[k])**2).sum()>gap*gap for k in o):o.append(j)
    return o
def tufts(P,N,W,idx,flow,L,w,lift,rng,flex=.4,rows=3,droop=.25,spin=.6,twist=0.):
    S=[]
    for j in idx:
        n=N[j]/np.linalg.norm(N[j]);f=flow(P[j],n);f=f-n*(f@n)*.85;f/=np.linalg.norm(f)+1e-9;l=(L(P[j]) if callable(L) else L)*(.8+.4*rng.random());a=np.cross(n,f);a/=np.linalg.norm(a)+1e-9;th=(rng.random()*2-1)*spin;a=a*np.cos(th)+n*np.sin(th);u0=rng.random()*.36;p=[];d=[];u=[];T=[];ww=w*(.8+.4*rng.random())
        for i in range(rows):
            t=i/(rows-1);c=f*l*t+n*(lift*l*np.sin(t*1.5))-V(0,1,0)*droop*l*t*t;hw=ww*(1.-.66*t**1.3)*.5
            for s in(-1,1):p.append(P[j]-n*.006*(l/.08));d.append(c+a*s*hw+n*.006*(l/.08)*(t>0));u.append((.02+u0+.30+.30*s*(1.-.50*t),.965-.86*t))
        for i in range(rows-1):k=i*2;T+=[[k,k+1,k+2],[k+1,k+3,k+2]]
        m=dict(P=np.array(p),D=np.array(d),UV=np.array(u),T=np.array(T),W=[W[j]]*len(p),flex=np.array([flex*(i//2)/(rows-1) for i in range(len(p))]));S.append(pack_sheet(m,1,1.))
    return S
def ribbon(R,D_,W,rows=3,flex=.4,u=(.02,.98),bend=0.,slope=None):
    """сплошная бахрома: корни R вдоль края, D_ — куда и на сколько свисает у каждого корня"""
    R=np.array(R,float);D_=np.array(D_,float);n=len(R);P=[];D=[];U=[];w=[];F=[];T=[]
    for i in range(n):
        for j in range(rows):t=j/(rows-1);P.append(R[i]);D.append(D_[i]*t+V(0,-1,0)*bend*np.linalg.norm(D_[i])*t*t);U.append((u[0]+(u[1]-u[0])*i/(n-1),.965-.91*t));w.append(W[i]);F.append(flex*t)
    for i in range(n-1):
        for j in range(rows-1):k=i*rows+j;T+=[[k,k+rows,k+1],[k+1,k+rows,k+rows+1]]
    return pack_sheet(dict(P=np.array(P),D=np.array(D),UV=np.array(U),T=np.array(T),W=w,flex=np.array(F)),1,1.)
def along_tail(r,b,breed,n):
    """середина хвоста: точка, направление, веса"""
    p=lambda k:r.pivot[ID[k]];C=np.array([p('Tail%d'%i) for i in(1,2,3,4,5)]+[b.tip]);B=['Tail1','Tail2','Tail3','Tail4','Tail5','Tail5'];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];o=[]
    for x in np.linspace(0,d[-1]*.985,n):
        j=min(4,int(np.searchsorted(d,x,side='right')-1));f=(x-d[j])/(d[j+1]-d[j]);q=C[j+1]-C[j];q/=np.linalg.norm(q);w={};w[ID[B[j]]]=1-f;w[ID[B[j+1]]]=w.get(ID[B[j+1]],0)+f;o.append((C[j]*(1-f)+C[j+1]*f,q,[(k,v) for k,v in w.items() if v>.02],x/d[-1]))
    return o
def fur(breed,r,m,lod,b=None):
    P,W=m['P'],m['W'];N=m['Nn'];rng=np.random.default_rng(7);H=r.pivot[ID['Head']];wy=r.pivot[ID['spine2']][1];wt=lambda *n:np.array([sum(x for j,x in w if j in {ID[k] for k in n}) for w in W]);S=[];q=P-H;I=m['isl'];far=1.9 if lod else 1.;big=1.6 if lod else 1.
    add=lambda ok,gap,flow,L,w,lift,**k:S.extend(tufts(P,N,W,scatter(P,ok,gap*far,rng),flow,L,w*big,lift,rng,rows=2 if lod else 3,**k));ear=wt('ear1_L','ear1_R')
    if breed=='tobet':
        neck=(wt('Neck1','Neck2','Neck3')>.35)&(I==0);add(neck,.070,lambda p,n:V(0,-.45,-.90),.090,.085,.26) # грива вокруг шеи
        add((I==0)&(P[:,2]>r.pivot[ID['Neck1']][2]-.02)&(P[:,1]<wy+.02)&(P[:,1]>.40)&(q[:,1]<-.12)&(wt('spine2','Neck1')>.5),.072,lambda p,n:V(0,-1,-.12),.080,.080,.20)
        add((I==0)&(P[:,1]>wy-.05)&(P[:,2]<.14)&(q[:,2]<-.12),.075,lambda p,n:V(n[0]*.7,-.10,-1),.072,.078,.20,droop=.1) # спина
        add((I==0)&(P[:,2]<-.30)&(N[:,2]<-.30)&(P[:,1]>.27)&(P[:,1]<wy-.04),.060,lambda p,n:V(0,-1,-.30),.092,.078,.30) # штаны
        add((I==0)&(N[:,1]<-.25)&(P[:,1]>.30)&(P[:,1]<.52)&(np.abs(P[:,2])<.28),.068,lambda p,n:V(n[0]*.3,-.35,-1),.056,.080,.26,droop=.3) # брюхо
        add((I==0)&(np.abs(N[:,0])>.6)&(P[:,1]>.40)&(P[:,1]<wy-.05)&(P[:,2]>-.38)&(P[:,2]<.24)&(wt('spine1','spine2','wolfhound','BackLeg1_L','BackLeg1_R','FrontShoulder_L','FrontShoulder_R')>.6),.095,lambda p,n:V(0,-.50,-1),.072,.085,.13) # бока
        add((I==0)&(wt('Head')>.6)&(q[:,2]<.06)&(q[:,1]<.03)&(q[:,1]>-.09),.052,lambda p,n:V(0,-.55,-.85),.058,.058,.24) # скулы
        add((I==0)&(wt('FrontLeg2_L','FrontLeg2_R','FrontLeg1_L','FrontLeg1_R')>.6)&(N[:,2]<-.35)&(P[:,1]>.16),.060,lambda p,n:V(0,-1,-.2),.050,.050,.26)
        A=along_tail(r,b,breed,9 if not lod else 5) # хвост пушистый со всех сторон
        for k in range(4 if not lod else 2):
            an=k*np.pi/(2 if not lod else 1)+.6;S.append(ribbon([c for c,_,_,_ in A],[(np.cos(an)*V(1,0,0)+np.sin(an)*np.cross(V(1,0,0),t))*.095*np.sin(np.pi*min(1,.22+.78*x))**.6*(1 if x<.99 else .4)+t*.055 for _,t,_,x in A],[w for _,_,w,_ in A],3 if not lod else 2,.25,(.02+.2*k,.98)))
    if breed=='tazy':
        # бурки на ушах, подвес на хвосте, лёгкие очёсы на ногах
        for s,n in((1,'L'),(-1,'R')):
            e=[(ID['ear1_'+n],1.)];zs=np.linspace(-.021,.023,4 if not lod else 2)
            for dx in((-.003,.004) if not lod else(0,)):S.append(ribbon([H+V(s*(.0480+.0045)+dx*s,-.036+.30*abs(z-.002),.030+z) for z in zs],[V(s*.004,-.112+.7*abs(z),z*.35-.006) for z in zs],[e]*len(zs),3 if not lod else 2,.5,(.05,.42) if dx<0 else (.5,.9)))
        A=along_tail(r,b,breed,11 if not lod else 5);S.append(ribbon([c for c,_,_,_ in A],[np.cross(V(1,0,0),t)*(1 if np.cross(V(1,0,0),t)[2]<0 else -1)*.062*np.sin(np.pi*min(1,.10+.86*x))**.7+t*.030 for _,t,_,x in A],[w for _,_,w,_ in A],3 if not lod else 2,.3))
        add((I==0)&(P[:,2]<-.31)&(N[:,2]<-.5)&(P[:,1]>.24)&(P[:,1]<.46),.042,lambda p,n:V(0,-1,-.25),.055,.036,.28)
    if breed=='mysyq':add((I==0)&(wt('Head')>.5)&(q[:,1]<.000)&(q[:,1]>-.03)&(q[:,2]<.032)&(q[:,2]>.0)&(np.abs(q[:,0])>.022),.013,lambda p,n:V(np.sign(p[0])*.35,-.6,-.8),.024,.018,.30,flex=.2)
    return S
def mat0(m):
    n=len(m['P']);return dict(P=m['P'],UV=m['UV'],T=m['T'],W=list(m['W']),mat=np.zeros(n),D=np.zeros((n,3)),ao=np.ones(n),flex=np.zeros(n),rigid=np.zeros(n))
def whole(breed,lod):
    global TU,UVv,UVu
    r,b,main,jw,tl=body(breed,lod);a=islands(breed,r,join_([main,jw]));k=(7 if breed=='tobet' else 6) if not lod else 4;n=(len(tl['P'])-1)//k;t=dict(P=tl['P'],T=tl['T'],W=tl['W'],isl=tl['isl'],UV=tail_uv(tl,n,k),Nn=normals(tl['P'],tl['T']));o=len(a['P'])
    m=dict(P=np.vstack([a['P'],t['P']]),T=np.vstack([a['T'],t['T']+o]),W=list(a['W'])+list(t['W']),isl=np.hstack([a['isl'],t['isl']]),UV=np.vstack([a['UV'],t['UV']]),Nn=np.vstack([a['Nn'],t['Nn']]));sheet=None
    if not lod:
        y,x=np.mgrid[0:N_*2,0:N_*2];UVu=(x+.5)/(N_*2);UVv=(y+.5)/(N_*2);TU=(UVu-.02)/.50;sheet=masks(breed,r,m)
    if breed=='tobet': # густая шерсть: лёгкие неровности
        e=np.array([sum(x for j,x in w if DOGN[j].startswith(('spine','Neck','wolf','Tail','BackLeg1','FrontShoulder'))) for w in m['W']]);m['P']=m['P']+m['Nn']*(e*(.005+.0045*noise(m['P'],16,4)))[:,None]
    B=mat0(m);B['ao']=.25+.75*occlude(B,B,reach=dict(tobet=.7,tazy=.6,mysyq=.24)[breed]);B['ao'][m['isl']==3]=.55;gg=dict(tobet=1.8,tazy=1.,mysyq=.6)[breed];low=m['P'][:,1]<.045*gg;B['ao'][low]=np.maximum(B['ao'][low],.60+.30*np.clip(m['P'][low,1]/(.045*gg),0,1));H=fur(breed,r,m,lod,b);Gm=masks.G.get(breed)
    for x in H if Gm is not None else []: # цвет и затенение клочка — как у кожи под корнем
        for i0 in range(len(x['P'])):
            k=int(((m['P']-x['P'][i0])**2).sum(1).argmin());u=m['UV'][k];x['rigid'][i0]=B['ao'][k];x['ao'][i0]=Gm[min(N_-1,max(0,int((1-u[1])*N_))),min(N_-1,max(0,int(u[0]*N_)))]
    j=[B]+H;f=lambda k:np.concatenate([np.asarray(x[k]) for x in j]);off=np.cumsum([0]+[len(x['P']) for x in j[:-1]]);out=dict(P=f('P'),UV=f('UV'),T=np.vstack([x['T']+o for x,o in zip(j,off)]),W=sum([list(x['W']) for x in j],[]),mat=f('mat'),D=f('D'),ao=f('ao'),flex=f('flex'),rigid=f('rigid'));return r,out,sheet,B
# движения ----------------------------------------------------------------
def level(r,m,c,mode=0):
    m=m.get('base',m)
    """опустить на землю: каждый кадр (0) или весь круг разом (1 — вскачь есть полёт)"""
    lo=np.array([r.skin(m,q,t)[:,1].min()-t[1] for q,t in zip(c['Q'],c['R'])]);R=np.array(c['R'],float)
    if mode:h=lo+R[:,1];h-=h.min();R[:,1]=-lo+h*.42 # полёт пониже, чем в игре
    else:R[:,1]=-lo
    R[:,0]=0;R[:,2]-=R[0,2];return dict(Q=c['Q'],R=R,T=c['T'])
from rig import qm,m2q,q2m
def slerp(a,b,t):
    a,b=np.array(a),np.array(b)
    if a@b<0:b=-b
    q=a*(1-t)+b*t;return q/np.linalg.norm(q)
def at(Q,u):n=len(Q);x=(u%1)*n;i=int(x)%n;return[slerp(a,b,x-int(x)) for a,b in zip(Q[i],Q[(i+1)%n])]
def strides(r,Q,names):
    """когда нога стоит: середина опоры каждой ноги, доля круга"""
    n=len(Q);out={}
    for k in names:
        z=[];y=[]
        for q in Q:G,O,_=r.fk(q,np.zeros(3));i=r.id[k];z.append(O[i][2]);y.append(O[i][1])
        z=np.array(z);dz=np.roll(z,-1)-z;s=dz<0;a=np.exp(2j*np.pi*np.arange(n)/n);out[k]=float(np.angle((a*s).sum())/(2*np.pi)%1)
    return out
def trot(r,walk):
    """рысь из шага: передние ноги сдвигаем так, чтобы диагональные шли вместе; размах чуть больше, тело пружинит"""
    Q=walk['Q'];s=strides(r,Q,['FrontToe_L','FrontToe_R','BackToe_L','BackToe_R']);d=((s['BackToe_R']-s['FrontToe_L']+.5)%1-.5+(s['BackToe_L']-s['FrontToe_R']+.5)%1-.5)/2;print('   шаг: середина опоры',{k:round(v,2) for k,v in s.items()},'сдвиг передних',round(d,3));n=len(Q);O=[];front=[i for i,a in enumerate(r.names) if a.startswith('Front')];legs=[i for i,a in enumerate(r.names) if a.startswith(('Front','Back'))];mean=[];
    for j in range(len(r.names)):
        a=Q[0][j].copy();m=sum((q[j] if q[j]@a>0 else -q[j]) for q in Q);mean.append(m/np.linalg.norm(m))
    for k in range(n):
        q=[x.copy() for x in Q[k]];f=at(Q,k/n-d)
        for i in front:q[i]=f[i]
        for i in range(len(q)):
            if i in legs:t=1.10;q[i]=slerp(mean[i],q[i],1.) if False else amp(mean[i],q[i],t)
            else:q[i]=slerp(mean[i],q[i],.35)
        O.append(q)
    return dict(Q=np.array(O),R=np.array(walk['R']),T=.46)
def amp(a,b,t):
    """поворот от a к b, усиленный в t раз"""
    inv=np.array([-a[0],-a[1],-a[2],a[3]]);d=qm(inv,b);d=d if d[3]>0 else -d;w=np.arccos(np.clip(d[3],-1,1))
    if w<1e-5:return b
    v=d[:3]/np.sin(w);return qm(a,np.r_[v*np.sin(w*t),np.cos(w*t)])
def speed(r,c,names):
    v=[];n=len(c['Q'])
    for k in names:
        H=np.array([r.fk(q,t)[1][r.id[k]] for q,t in zip(c['Q'],c['R'])]);dz=(np.roll(H[:,2],-1)-H[:,2])/(c['T']/n);low=H[:,1]<H[:,1].min()+.35*(H[:,1].max()-H[:,1].min());low&=np.roll(low,-1);v.append(-np.median(dz[low]) if low.any() else 0)
    return float(np.median(v)),[round(float(x),2) for x in v]
def clips(r,m,g,breed=None):
    from it import Dae
    A='animation/quadraped/wolfhound_';o={};wolf=Dae('meshes/skeletal/wolf.dae');r.k=.355*g
    def take(f,n,a,b,loop=False):
        e=Dae(A+f+'.dae');ts=next(iter(e.clip().values()))[0];t=np.linspace(ts[0]+a,ts[0]+b,n+1)[:-1] if loop else np.linspace(ts[0]+a,ts[0]+b,n);c=r.clip(A+f+'.dae',times=t);c['T']=float(b-a);return c
    e=Dae(A+'walk.dae');L=(lambda t:float(t[-1]-t[0]))(next(iter(e.clip().values()))[0]);o['run']=level(r,m,take('walk',14,0,L,True),1);w=retarget(r,wolf,WOLF,'wolf_walk',16,.355*g);o['walk']=level(r,m,w);o['trot']=level(r,m,trot(r,w));o['trot']['R'][:,1]+=.012*g*(1-np.cos(np.arange(16)/16*4*np.pi+.6))/2
    o['stand']=level(r,m,take('idle_long',1,0,0));o['bow']=level(r,m,take('idle1',13,.30,4.45))
    if breed:
        from otyru import lay,dream
        c,tr=lay(r,breed);o['lie']=c;D_=dream(r,breed,c,tr);D_.pop('_curl');o.update(D_)
    return o
