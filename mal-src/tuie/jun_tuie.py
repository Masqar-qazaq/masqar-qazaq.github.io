# верблюд: подробная глина -> лёгкие сетки с весами, длиной и направлением шерсти -> tuie2.json
import sys;sys.path[:0]=['/home/claude/itter','/home/claude/adam','/home/claude/janly']
from bas_tuie import *
import jun_it as J
from jun_it import ss,S_,lapm,along,grow,part,top4,unwrap,b64,Tree,vnormals,ao
import time
P_=PV.copy();P_[ID['Bot_Jaw_1']]=HO+J_;p=lambda n:P_[ID[n]];LM=.260
class D_:K='tuie';h=HO
def close(V,w,sg):
    j=p('Bot_Jaw_1');q=V-j;a=sg*TH*w;c,n=np.cos(a),np.sin(a);return np.c_[V[:,0],q[:,1]*c-q[:,2]*n+j[1],q[:,1]*n+q[:,2]*c+j[2]]
def clay():
    c=tuie();V,T=c.mesh(*BOX,.0052);H=V-HO;fu=c.sub('u').f(V);fj=c.sub(['j']).f(V);hf=c.sub(['h','hj'],1).f(V);w=ss(-.016,.016,fu-fj)*ss(.06,.15,H[:,2]);md=ss(.0045,.0010,np.abs(hf))*(H[:,2]>.12);lip=ss(.024,.008,hf)*(H[:,2]>.16);A=lapm(V,T)
    for _ in range(12):w=.5*w+.5*(A@w)
    w=np.where(fj<fu-.006,np.maximum(w,ss(.08,.17,H[:,2])),w)
    for _ in range(4):w=.5*w+.5*(A@w)
    keep=np.maximum(ss(.02,.12,H[:,2])*ss(-.16,-.10,H[:,1]),ss(.14,.09,V[:,1]))*.9;k=(1-keep)[:,None];P=V.copy()
    for i in range(40):
        for l in(.5,-.52):P=P+l*k*(A@P-P)
    return P,T,w,md,lip
def weights(V,T,jw):
    n=len(V);W=np.zeros((n,len(NM)));x=np.abs(V[:,0]);sg=V[:,0]>=0;y,z=V[:,1],V[:,2];L=np.linalg.norm;S=('Pelvis','Spine','Spine1','Spine2','Neck_01','Neck_03','Neck_04','Head');C=[p(k) for k in S]
    # горбы и брюхо едут со своим куском спины: проекция по z, шея — по ломаной
    s,_=along(V,C);K=np.r_[0,np.cumsum([L(b-a) for a,b in zip(C[:-1],C[1:])])];sb=np.interp(z,[c[2] for c in C[:5]],K[:5]);sb=np.where(z<C[0][2],K[0]-.1,sb);f=ss(.52,.72,z);s=s*f+sb*(1-f);w=part(s,K,[.10,.14,.14,.17,.13,.11,.10,.08])
    for k,nm in enumerate(S):W[:,ID[nm]]=w[k]
    hd=ss(-.055,.045,(y-HO[1])+.55*(z-1.16)+.02)*(z>.95)*(y>1.6);W*=(1-hd)[:,None];W[:,ID['Head']]+=hd
    def limb(names,m,knots,wd):
        for sd,q in(('_L',sg),('_R',~sg)):
            a=part(-y,[-k for k in knots],wd)
            for k,nm in enumerate(names):W[q,ID[nm+sd]]+=(a[k]*m)[q]
    Y=lambda ns:[p(k+'_L') for k in ns]
    F=Y(['Hoof','Hand','Forearm','Arm','upperarm']);ax=np.interp(y,[q[1] for q in F]+[1.50],[q[2] for q in F]+[.36]);r=np.interp(y,[.3,.9,1.1,1.3,1.5],[.10,.13,.17,.20,.20]);m=ss(1.42,1.06,y)*np.where(y<.98,1,1-ss(.70,1.45,np.abs(z-ax)/r))*np.where(y<.99,1,ss(.06,.155,x))*(z>-.02);W*=(1-m)[:,None];limb(['upperarm','Arm','Forearm','Hand','Hoof'],m,[1.239,1.107,.542,.130,.060],[.10,.09,.065,.035,.022])
    sh=ss(.36,.10,np.hypot((y-1.36)*.9,z-.40))*ss(.08,.18,x)*(1-m)*.6
    for sd,q in(('_L',sg),('_R',~sg)):W[q]*=(1-sh[q])[:,None];W[q,ID['shoulder'+sd]]+=sh[q]
    tl,dt=along(V,[p('Tail'),p('Tail_02'),np.array([0,.85,-.810])]);tail=(dt<.060)&(x<.046)&(z<-.765)&(y<1.43);tail=grow(T,tail,y<.95);print('хвост',int(tail.sum()))
    B=Y(['Hoof_back','Foot','Shin','Foreleg','Leg','Thigh']);ax=np.interp(y,[q[1] for q in B],[q[2] for q in B]);r=np.interp(y,[.3,.7,1.0,1.2,1.45],[.10,.12,.17,.22,.23]);m=ss(1.52,1.16,y)*np.where(y<.95,1,1-ss(.65,1.5,np.abs(z-ax)/r))*np.where(y<.99,1,ss(.03,.13,x))*(z<-.02);m=np.where(tail,0,m);W*=(1-m)[:,None];limb(['Thigh','Leg','Foreleg','Shin','Foot','Hoof_back'],m,[1.435,1.322,1.012,.590,.125,.062],[.09,.08,.085,.065,.032,.020])
    tw=np.where(tail,ss(1.44,1.36,y),0);a=ss(1.18,1.07,y);W*=(1-tw)[:,None];W[:,ID['Tail']]+=tw*(1-a);W[:,ID['Tail_02']]+=tw*a
    A=lapm(V,T)
    for _ in range(70):W=.5*W+.5*(A@W)
    W*=(1-jw)[:,None];W[:,ID['Bot_Jaw_1']]+=jw;W=np.maximum(W,0);return W/W.sum(1)[:,None],tail,hd
def comb(V,T,N,tail,hd,jw,md,lip):
    x,y,z=V.T;ax=np.abs(x);H=V-HO;n=len(V);C=[p(k) for k in('Spine2','Neck_01','Neck_03','Neck_04','Head')];sn,_=along(V,C);tt=np.array([(b-a)/np.linalg.norm(b-a) for a,b in zip(C[:-1],C[1:])]);kk=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(C[:-1],C[1:])])];i=np.clip(np.searchsorted(kk,sn)-1,0,3);t=tt[i];u=np.c_[t[:,0]*0,-t[:,2],t[:,1]];under=(N*u).sum(1)  # u — к горлу
    nk=ss(.50,.70,z)*(1-hd);D=np.tile([0,-.75,-.60],(n,1));hp=ss(1.55,1.75,y)*(z<.55);D=D*(1-hp)[:,None]+np.array([0,-1.,-.12])*hp[:,None];D=D*(1-nk)[:,None]+np.array([0,-1.,-.10])*nk[:,None]
    nose=np.array([0,.035,.52]);f=H-nose;f/=np.maximum(np.linalg.norm(f,axis=1),1e-6)[:,None];f[:,1]-=.25*ss(.05,-.06,H[:,1]);D=D*(1-hd)[:,None]+f*hd[:,None];top=ss(.120,.155,H[:,1])*ss(.16,.08,H[:,2])*hd*(ax<.085);D=D*(1-top)[:,None]+np.c_[np.sign(x)*.35,np.full(n,.25),np.full(n,-.75)]*top[:,None]
    lg=np.where(z>-.1,ss(1.22,1.0,y),ss(1.20,.95,y))*(z<.75);D=D*(1-lg)[:,None]+np.array([0,-1.,-.12])*lg[:,None];D=np.where(tail[:,None],np.array([0,-1.,0.]),D);tip=ss(1.90,1.99,y)*(z<.6);D=D*(1-tip)[:,None]+np.array([.9,-.55,-.1])*tip[:,None]
    A=lapm(V,T)
    for _ in range(40):D=.5*D+.5*(A@D)
    D=D-(D*N).sum(1)[:,None]*N;D/=np.maximum(np.linalg.norm(D,axis=1),1e-6)[:,None]
    L=np.full(n,.030);L=L+.012*ss(1.48,1.56,y)*(z<.6);L=L+.014*hp;L=L+.070*ss(1.62,2.03,y)**1.5*(z<.6);ch=ss(.30,.50,z)*ss(1.30,1.10,y)*ss(.20,.10,ax)*(1-hd);L=L+.060*ch
    bd=ss(.05,.75,under);cr=ss(.25,.85,-under);ln=.034+.185*bd*np.interp(sn,[0,.18,.45,.85,1.15,1.35],[.55,.90,1.,1.,.85,.55])+.050*cr;L=L*(1-nk)+ln*nk
    zf=H[:,2];fl=np.interp(zf,[-.05,.05,.13,.20,.30,.45],[.060,.045,.022,.011,.008,.005]);L=L*(1-hd)+fl*hd;L=np.maximum(L,.125*top);jb=ss(-.02,-.08,H[:,1])*ss(.17,.06,zf)*hd;L=L+.085*jb;ear=ss(.095,.110,ax)*ss(.165,.185,H[:,1])*hd;L=L*(1-ear)+.014*ear
    # «шаровары» на передних: длинная шерсть до запястья; ниже — коротко
    a=ss(1.28,1.05,y)*ss(.58,.74,y)*(z>.0)*(z<.72);L=L*(1-a)+a*np.interp(y,[.60,.74,.95,1.2],[.060,.110,.115,.070]);q=ss(.66,.56,y)*(z>0);L=L*(1-q)+.0085*q;b=(z<0)*(~tail);qb=ss(1.12,.80,y)*b;L=L*(1-qb)+np.interp(y,[.10,.60,.80,1.0],[.0075,.0085,.013,.024])*qb;L=np.where(tail,np.interp(y,[.84,.95,1.05,1.15,1.40],[.110,.120,.085,.035,.030]),L);L=np.where((y<.10),.0055,L)
    L=L*(1-jw)+(np.interp(zf,[.10,.20,.30,.42],[.040,.018,.012,.007])+np.clip(-N[:,1],0,1)*np.interp(zf,[.08,.16,.24,.32],[.075,.050,.018,.0]))*jw;d=np.linalg.norm(np.abs(V*[1,0,0])+H*[0,1,1]-EYE['c'],axis=1);L*=ss(.0235,.036,d)*.94+.06;ns=ss(.018,.010,np.linalg.norm((np.abs(V*[1,0,0])+H*[0,1,1]-np.array([.040,.036,.455]))*[1,1.2,.8],axis=1));L*=1-.9*ns;L*=1-.5*lip;cal=ss(.085,.055,np.linalg.norm((np.abs(V*[1,0,0])+V*[0,1,1]-np.array([.193,.535,.400]))*[1,.8,1],axis=1));L*=1-.85*cal
    for _ in range(8):L=.5*L+.5*(A@L)
    L*=1-ss(.1,.6,md);return D,L,np.maximum(ns,cal*.5),ear
def eyes(seg):
    EY=J.EYE;J.EYE={**EY,'tuie':EYE};r=J.eyes(D_,seg);J.EYE=EY;return r
def thinner(V,T,n,hk):return J.thinner(D_,V,T,n,hk)
def main():
    t0=time.time();Vo,T,jw,md,lip=clay();V=close(Vo,jw,-1.02);N=vnormals(V,T);W,tail,hd=weights(V,T,jw);Dd,L,ns,ear=comb(V,T,N,tail,hd,jw,md,lip);print('глина',len(T),round(time.time()-t0,1),flush=True);rig=Tree(V,T);out=dict(pivot=np.round(P_,4).ravel().tolist(),lod=[])
    for li,(n,hk) in enumerate(((11000,1.7),(3600,1.5),(1000,1.2))):
        f,(i,a,b)=thinner(Vo,T,n,hk);at=lambda X:rig.at(i,a,b,X);P=at(V);Nn=vnormals(P,f);vm,I,uv=unwrap(P,f,520.);M=at(N);M/=np.linalg.norm(M,axis=1)[:,None];mix=.5*Nn+.5*M;mix/=np.linalg.norm(mix,axis=1)[:,None];c1=lambda q:at(np.asarray(q,float)[:,None])[:,0];Wl=at(W);Dl=at(Dd);Dl/=np.linalg.norm(Dl,axis=1)[:,None];Ll=c1(L);O=ao(P,mix,[Tree(P,f)],60,.70,0.);O=np.maximum(O,.60*ss(.30,.20,P[:,1]));z0=np.zeros(len(vm));parts=[(P[vm],mix[vm],Dl[vm],Ll[vm],O[vm],uv,Wl[vm],z0,I,c1(ear)[vm],c1(md)[vm],np.maximum(c1(lip)*.5,c1(ns))[vm])]
        ve,ne,ue,te=eyes(14 if li==0 else 10 if li==1 else 6);k=len(ve);z=np.zeros(k);parts.append((ve,ne,ne*0+[0,0,1],z,z+1,ue,np.tile(np.eye(len(NM))[ID['Head']],(k,1)),z+1,te,z,z,z));o=0;TT=[]
        for q in parts:TT.append(q[8]+o);o+=len(q[0])
        nb=len(parts[0][8]);Pa,Na,Da,La,Oa,Ua,Wa,Ma=[np.concatenate([q[j] for q in parts]) for j in range(8)];EW,X1,X2=[np.concatenate([q[j] for q in parts]) for j in(9,10,11)];TT=np.vstack(TT);bo,bw=top4(Wa);s8=lambda v:np.round(np.clip(v,-1,1)*127).astype(np.int8);u8=lambda v:np.round(np.clip(v,0,1)*255).astype(np.uint8)
        out['lod'].append(dict(n=len(Pa),body=nb*3,us=16,ps=14000,P=b64(np.round(Pa*14000).astype('<i2').T.copy()),N=b64(s8(Na).T.copy()),D=b64(s8(Da).T.copy()),E=b64(np.c_[u8(np.sqrt(np.clip(La/LM,0,1))),u8(Oa),Ma.astype(np.uint8),u8(EW)].T.copy()),X=b64(np.c_[u8(X1),u8(X2)].T.copy()),U=b64(np.round(np.clip(Ua/16,0,1)*65535).astype('<u2').T.copy()),B=b64(bo.T.copy()),W=b64(bw.T.copy()),I=b64(TT.astype('<u2'))));print('  лёгкая',n,'граней',len(TT),'точек',len(Pa),'лист, м',Ua[:len(parts[0][0])].max(0).round(2),round(time.time()-t0,1),flush=True)
        if li==0:hi=(P,f,mix,Ll,O,c1(ns),ve,te)
    json.dump(out,open('tuie2.json','w'),separators=(',',':'));print('tuie2.json',len(json.dumps(out))//1024,'КБ');P,f,Nn,Ll,O,no,ve,te=hi;col=np.c_[Ll/.15,O,no];V2=np.vstack([P,ve]);T2=np.vstack([f,te+len(P)]);C2=np.vstack([col,np.tile([.1,.06,.04],(len(ve),1))]);h=HO
    I=[view(V2,T2,e,t,fv,640,520,col=C2) for e,t,fv in(((7.5,1.6,.6),(0,1.05,.32),24),((4.6,1.9,6.0),(0,1.05,.25),24),((1.25,h[1]+.18,h[2]+.85),(0,h[1]+.03,h[2]+.20),26))];cv2.imwrite('pre/jun.jpg',sheet(I,3),[1,90])
if __name__=='__main__':main()
