# лошадь: подробная глина -> лёгкие сетки с весами прежнего скелета, длиной и ходом шерсти, глазами; грива, чёлка и хвост прядями; сбруя пересажена на новое тело -> jylqy2.json
import sys;sys.path[:0]=['/home/claude/itter','/home/claude/adam','/home/claude/janly','/home/claude/jylqy']
from bas_jy import *
import jun_it as J,json,time
from jun_it import S_,lapm,along,grow,part,top4,unwrap,b64,Tree,vnormals,ao
from vid import *
from bas_jy import ss,V,D,H,N_,O
RIG=json.load(open('/home/claude/mal_a/out/mal.json'))['horse'];NM=RIG['names'];ID={n:i for i,n in enumerate(NM)};P_=np.array(RIG['pivot']).reshape(-1,3);LM=.060;HO_=P_[ID['Head']]
class D_:K='horse';h=np.array([0,1.700,1.160])
one=lambda nm,k:np.tile(np.eye(len(NM))[ID[nm]],(k,1))
def clay():
    X,T=mesh((0,-.02,-.90),(.40,2.06,1.60),.0056);A=lapm(X,T);hs=(X-O)@D;hh=(X-O)@N_
    keep=np.maximum(ss(1.0,1.10,X[:,2])*ss(1.30,1.40,X[:,1]),ss(.55,.45,X[:,1]));k=(1-.85*keep)[:,None];P=X.copy()
    for i in range(26):
        for l in(.5,-.52):P=P+l*k*(A@P-P)
    return P,T,X
def weights(X,T,Q):
    """веса прежней лошади с ближайшего места её тела; уши, голова и копыта — строго"""
    t=Tree(OS['V'],OS['T']);_,i,a,b=t.near(X);W=np.maximum(t.at(i,a,b,OS['w'].astype(float)),0);x,y,z=X.T;ax=np.abs(x);sg=x>=0
    _,pr=field(Q,True);ear=ss(.006,-.004,pr['ear']-pr['hd'])*ss(.0,.022,(np.abs(Q*[1,0,0])+Q*[0,1,1]-EB)@(EA._p(1)-EB)+.004);hoofm=(pr['ho']<pr['f2']+.0015)&(y<.14)
    hd=ss(1.010,1.085,z)*(y>1.3) # голова отделяется от шеи за ганашами
    for nm in('ear_R','ear_L'):W[:,ID['Head']]+=W[:,ID[nm]];W[:,ID[nm]]=0
    neck=[ID[n] for n in('Neck','Neck_1','Neck_2')];W[:,ID['Head']]*=.0+hd*1.;s=W[:,neck].sum(1)+1e-6;tot=W.sum(1);rest=(1-hd)
    W=W*rest[:,None];W[:,ID['Neck_2']]+=np.where(tot<.5,rest*.5,0);W[:,ID['Head']]=hd
    tl,_=along(X,[P_[ID[n]] for n in('Tail','Tail_3','Tail_5','Tail_7')]);dk=ss(.004,-.006,pr['dk']-fold(Q))*ss(1.42,1.36,y)*(z<-.60)*(ax<.06);kn=np.r_[0,np.cumsum([np.linalg.norm(P_[ID[b_]]-P_[ID[a_]]) for a_,b_ in(('Tail','Tail_3'),('Tail_3','Tail_5'))])];tp=part(tl,kn,[.05,.05,.06]);tn=[ID[n] for n in('Tail','Tail_3','Tail_5','Tail_7','Tail_9')]
    for n in tn:W[:,ID['Spine']]+=W[:,n];W[:,n]=0
    W*=(1-dk)[:,None]
    for q,n in enumerate(tn[:3]):W[:,n]+=tp[q]*dk
    W/=W.sum(1)[:,None];A=lapm(X,T)
    for _ in range(26):W=.5*W+.5*(A@W)
    for nm,q in(('ear_L',sg),('ear_R',~sg)):W[q]*=(1-ear[q])[:,None];W[q,ID[nm]]+=ear[q]
    for _ in range(3):W=.5*W+.5*(A@W)
    hf=np.where(hoofm,1.,0.)
    for nm,q in(('Hoof_L',sg&(z>0)),('Hoof_R',(~sg)&(z>0)),('Hoof_back_L',sg&(z<0)),('Hoof_back_R',(~sg)&(z<0))):W[q]*=(1-hf[q])[:,None];W[q,ID[nm]]+=hf[q]
    return W/W.sum(1)[:,None],pr,ear,hf,hd,dk
def comb(X,T,N,pr,ear,hf,hd,dk,Q):
    x,y,z=X.T;ax=np.abs(x);n=len(X);hs=(X-O)@D/HS;hh=(X-O)@N_/HS;Dd=np.tile([0,-.42,-1.],(n,1));nk=ss(.45,.70,z)*ss(1.02,1.16,y)*(1-hd);Dd=Dd*(1-nk)[:,None]+np.array([0,-1.,-.62])*nk[:,None]
    ch=ss(.62,.78,z)*ss(1.20,1.08,y)*(1-hd);Dd=Dd*(1-ch)[:,None]+np.array([0,-1.,-.15])*ch[:,None]
    f=D+N_*0;f=np.tile(f,(n,1))+np.c_[np.sign(x)*.45*ss(.02,.08,ax),0*x,0*x];ck=ss(-.085,-.135,hh)*ss(.40,.28,hs);f=f*(1-ck)[:,None]+np.array([0,-.75,-.65])*ck[:,None];top=ss(.10,.02,hs);f=f*(1-top)[:,None]+np.array([0,.2,-1.])*top[:,None];Dd=Dd*(1-hd)[:,None]+f*hd[:,None]
    lg=np.where(z>0,ss(.98,.80,y),ss(1.0,.82,y))*np.where(z>0,(z>.38),(z<-.28));Dd=Dd*(1-lg)[:,None]+np.array([0,-1.,-.10])*lg[:,None];Dd=Dd*(1-dk)[:,None]+np.array([0,-1.,-.2])*dk[:,None]
    er=ear;U=EA._p(1)-EB;ud=np.c_[np.sign(x)*U[0],0*x+U[1],0*x+U[2]];Dd=Dd*(1-er)[:,None]+ud*er[:,None];A=lapm(X,T)
    for _ in range(40):Dd=.5*Dd+.5*(A@Dd)
    Dd=Dd-(Dd*N).sum(1)[:,None]*N;Dd/=np.maximum(np.linalg.norm(Dd,axis=1),1e-6)[:,None]
    # длина, метры (лето; зимой шейдер удлиняет)
    L=np.full(n,.0100);bl=ss(.86,.76,y)*(np.abs(z)<.42);L=L+.006*bl;L=np.where(ch>.3,.0115,L);L=L*(1-nk)+.0105*nk;gr=nk*ss(.05,.9,-(N@np.array([0,.55,-.83])))*ss(.10,.05,ax);L=L+.008*gr
    fl=np.interp(hs,[-.05,.08,.20,.35,.46,.56],[.0095,.0080,.0062,.0050,.0032,.0018]);jb=ss(-.17,-.22,hh)*ss(.44,.25,hs);fl=fl+.011*jb;L=L*(1-hd)+fl*hd
    bk=np.clip(-N[:,2],0,1);ll=np.interp(y,[.10,.14,.19,.25,.35,.50,.75,1.0],[.0100,.0085,.0078,.0070,.0068,.0072,.0085,.0100])+bk**1.6*np.interp(y,[.085,.13,.17,.21,.26,.34,.45,.60],[.006,.026,.046,.048,.030,.014,.006,.002]);L=L*(1-lg)+ll*lg # щётки сзади на путах
    gt=np.interp(z,[.44,.50,.60,.70,.80,.90,1.0,1.06],[1.454,1.487,1.565,1.651,1.739,1.814,1.861,1.876]);gm=ss(.060,.012,gt-y)*ss(.43,.50,z)*ss(1.10,1.05,z)*ss(.080,.035,ax);L=L+.007*gm
    cr=np.exp(-((y-.1115-.553*(z-np.where(z>0,.594,-.568))+9.9*(ax-np.where(z>0,.127,.123))**2)/.014)**2)*(y<.18);L=np.maximum(L,.0125*cr)
    inn=ss(.0035,.0,np.abs(pr['ec']))*(ear>.3);L=L*(1-er)+(.0060+.009*inn)*er;L=L*(1-dk)+.010*dk
    d=np.linalg.norm(np.abs(X*[1,0,0])+X*[0,1,1]-EC_,axis=1);L*=ss(.022,.036,d)*.92+.08;L*=1-hf
    nh=ss(.0045,.0005,np.abs(pr['cu']))*(hs>.35);ml=hl([(.575,-.112,0),(.570,-.113,.018),(.553,-.115,.033),(.528,-.115,.042),(.498,-.113,.0475),(.466,-.110,.0505)]);_,dm=along(np.abs(X*[1,0,0])+X*[0,1,1],[np.array(q) for q in ml]);lip=ss(.0085,.0030,dm)*(hs>.42);bare=np.maximum(nh,lip*.8);L*=1-bare
    for _ in range(5):L=.5*L+.5*(A@L)
    L*=1-hf;L=np.where(bare>.7,0,L);return Dd,L,bare,inn
def cavity(X,T,N,hd,hf,bare):
    A=lapm(X,T);P=X.copy();c=[]
    for k in range(1,97):
        P=.5*P+.5*(A@P)
        if k in(14,96):c.append(((P-X)*N).sum(1))
    a=np.clip(c[0]/.0011,-1,1);b=np.clip(c[1]/.0045,-1,1);lg=ss(.80,.60,X[:,1]);k=np.maximum(np.maximum(hd,lg),.45)
    print('впадины: мелкие мм',np.percentile(c[0]*1e3,[5,50,95]).round(2),'крупные',np.percentile(c[1]*1e3,[5,50,95]).round(2));q=1-k*(.30*a+.26*b);return np.clip(q,.42,1.18)*(1-hf)+hf
def eyes(seg):
    """глаз — широкая чашка вровень с веками: радиус .042, в поперечнике 54 мм; свет по ней как по шару"""
    X=[];U=[];T=[];N=[];na=6 if seg>10 else 4;RC=.042;am=np.arcsin(.0268/RC);C=EYE+EAX*(.0364-RC)
    for s in(1,-1):
        o=len(X);m=np.array([s,1,1]);a_=EAX*m;v=E2*m;u=-E1*m;u=u-(u@a_)*a_;u/=np.linalg.norm(u);v=v-(v@a_)*a_-(v@u)*u;v/=np.linalg.norm(v);u=u*s;c=C*m;X.append(c+a_*RC);N.append(a_);U.append((.5+(0 if s>0 else 1),.5))
        for i in range(1,na+1):
            a=i/na*am;h=np.sin(a)/np.sin(am);b=h*1.0
            for j in range(seg):t=2*np.pi*j/seg;r_=u*np.cos(t)+v*np.sin(t);X.append(c+(a_*np.cos(a)+r_*np.sin(a))*RC);N.append(a_*np.cos(b)+r_*np.sin(b));U.append((.5+.5*h*np.cos(t)+(0 if s>0 else 1),.5+.5*h*np.sin(t)))
        q=[(o,o+1+j,o+1+(j+1)%seg) for j in range(seg)]
        for i in range(1,na):
            for j in range(seg):a=o+1+(i-1)*seg+j;b=o+1+(i-1)*seg+(j+1)%seg;q+=[(a,a+seg,b+seg),(a,b+seg,b)]
        T+=q if np.cross(u,v)@a_>0 else [(a,c_,b) for a,b,c_ in q]
    return np.array(X),np.array(N),np.array(U)*[.5,1],np.array(T)
NOS=H(.495,-.068,.052)
def thinner(P,T,n,hk):
    import pyfqmr
    sg=np.where(P[:,0]>=0,1.,-1.)[:,None];Q=P.copy();w=ss(.80,.14,np.linalg.norm(P-D_.h,axis=1))[:,None];Q=Q+(hk-1)*w*(P-D_.h)
    for c,k,R in((NOS,2.2,.075),(EYE+EAX*.03,1.7,.085),(np.array([.127,.05,.60]),1.25,.16),(np.array([.123,.05,-.57]),1.25,.16)):cc=c*np.c_[sg,sg*0+1,sg*0+1];d=P-cc;Q=Q+(k-1)*np.where(hk>1.3,1,.3)*ss(R,R*.35,np.linalg.norm(d,axis=1))[:,None]*d
    v,f=Q*100,T
    for a in(6,8,8):
        if len(f)<=n*1.05:break
        m=pyfqmr.Simplify();m.setMesh(np.array(v,np.float64),np.array(f,np.int32));m.simplify_mesh(target_count=n,aggressiveness=a,max_iterations=180,preserve_border=False,verbose=False);v,f,_=m.getMesh()
    v=np.array(v)/100;f=np.array(f).astype(np.int64);ar=np.linalg.norm(np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]]),axis=1);ok=np.nonzero(ar>1e-10)[0];t=Tree(Q*100,T[ok]);_,i,a,b=t.near(v*100);return f,(ok[i],a,b)
def tack(X,T):
    """сбруя со старого тела на новое: то же место, тот же отступ"""
    d=np.load('/home/claude/jylqy/old.npz');to=Tree(OS['V'],OS['T']);No=vnormals(OS['V'],OS['T']);tn=Tree(X,T);Nn=vnormals(X,T);out=[];near=[]
    for li in(0,1):
        P=d[f'P{li}']+d[f'D{li}'];E=d[f'E{li}'][:,2];i=np.nonzero(E>2.5)[0];q=P[i];r,k,a,b=to.near(q);c=to.at(k,a,b);n=to.at(k,a,b,No);off=np.sign(((q-c)*n).sum(1))*r;r2,k2,a2,b2=tn.near(c);c2=tn.at(k2,a2,b2);n2=tn.at(k2,a2,b2,Nn);n2/=np.linalg.norm(n2,axis=1)[:,None];lo=np.where(E[i]<3.5,.008,.005);q2=c2+n2*np.maximum(off,lo)[:,None];far=ss(.05,.10,np.abs(off))[:,None];q2=q2*(1-far)+(q+(c2-c)*.6)*far;stay=(q[:,2]<.44)[:,None];q2=np.where(stay,q,q2);
        # кожаное крыло седла лежало местами под попоной: отодвигаем ровно настолько, чтобы легло сверху
        I_=d[f'I{li}'];mt=E[I_[:,0]];full=P.copy();full[i]=q2
        if li==0:
            bl=Tree(full,I_[mt==3]);f4=I_[mt==4];c4=full[f4].mean(1);fl=f4[(np.abs(c4[:,2]-.04)<.17)&(np.abs(c4[:,0])>.15)&(c4[:,1]>.78)&(c4[:,1]<1.34)&(np.abs(full[f4][:,:,0]).max(1)<.305)];k_=np.round(P*3000).astype(int);_,ix=np.unique(k_,axis=0,return_inverse=True);ix=ix.ravel();g4=ix[f4];from scipy.sparse import csr_matrix;from scipy.sparse.csgraph import connected_components as cc_;_,lb=cc_(csr_matrix((np.ones(2*len(g4)),(np.r_[g4[:,0],g4[:,1]],np.r_[g4[:,1],g4[:,2]])),(ix.max()+1,)*2),directed=False);zl=np.full(lb.max()+1,9.);np.minimum.at(zl,lb[g4].ravel(),P[f4][:,:,2].ravel());fl=fl[zl[lb[ix[fl[:,0]]]]<-.05]
            for _ in range(14):
                sh=np.zeros(len(P))
                for a0,a1 in((.33,.33),(.05,.05),(.9,.05),(.05,.9),(.5,.45),(.02,.5),(.5,.02)):
                    w_=np.array([1-a0-a1,a0,a1]);c_=(full[fl]*w_[None,:,None]).sum(1);sg=np.sign(c_[:,0]);o=c_*1.;o[:,0]=sg*.6;r_,h_,_,_=bl.ray(o,np.c_[-sg,sg*0,sg*0],.6);need=np.where(h_>=0,.007-(np.abs(c_[:,0])-(.6-r_)),0)
                    for v_ in range(3):np.maximum.at(sh,fl[:,v_],np.maximum(need,0))
                if sh.max()<5e-4:break
                # совпадающие точки двигаются вместе
                k_=np.round(full*3000).astype(int);_,ix=np.unique(k_,axis=0,return_inverse=True);ix=ix.ravel();mx=np.zeros(ix.max()+1);np.maximum.at(mx,ix,sh);sh=np.where(np.isin(np.arange(len(P)),np.unique(fl)),mx[ix],0);full[:,0]+=np.sign(full[:,0])*sh
            print('  крыло седла подвинуто до, мм',(np.abs(full-P).max()*1e3).round(1),'граней',len(fl));q2=full[i]
        out.append((i,q2));near.append((q2,E[i]));print('сбруя',li,len(i),'сдвиг до',np.linalg.norm(q2-q,axis=1).max().round(3))
    return out
def main():
    t0=time.time();X,T,Q=clay();N=vnormals(X,T);print('глина',len(X),len(T),round(time.time()-t0,1),flush=True);W,pr,ear,hf,hd,dk=weights(X,T,Q);Dd,L,bare,inn=comb(X,T,N,pr,ear,hf,hd,dk,Q);print('веса и ход шерсти',round(time.time()-t0,1),flush=True)
    tk=tack(X,T);d=np.load('/home/claude/jylqy/old.npz');E0=d['E0'][:,2];I0=d['I0'];m0=E0[I0[:,0]];qp=d['P0']+d['D0'];qp[tk[0][0]]=tk[0][1];cover=Tree(qp,I0[(m0==3)|(m0==4)|(m0==6)]);r,i,_,_=cover.ray(X-N*.004,N,.060);under=np.where(i>=0,1.,0.);A=lapm(X,T)
    for _ in range(10):under=np.maximum(.5*under+.5*(A@under),under*0)
    under=ss(.15,.6,under);print('под сбруей',int((under>.5).sum()))
    CV=cavity(X,T,N,hd,hf,bare);rig=Tree(X,T);out=dict(pivot=np.round(P_,4).ravel().tolist(),lod=[],tack=[dict(i=b64(np.asarray(i).astype('<u2')),p=b64(np.round(q*8000).astype('<i2').T.copy())) for i,q in tk]);Xs=X
    for li,(n,hk) in enumerate(((12500,1.75),(3900,1.5),(1150,1.2))):
        f,(i,a,b)=thinner(Xs,T,n,hk);at=lambda q:rig.at(i,a,b,q);P=at(X);Nn=vnormals(P,f);vm,I,uv=unwrap(P,f,520.);M=at(N);M/=np.linalg.norm(M,axis=1)[:,None];mix=.45*Nn+.55*M;mix/=np.linalg.norm(mix,axis=1)[:,None];c1=lambda q:at(np.asarray(q,float)[:,None])[:,0];hh_=ss(.35,.75,c1(hf))[:,None];cz=np.where(P[:,2]>0,.594+.030,-.568+.030)+(.05-P[:,1])*.35;kn=np.c_[P[:,0]-np.sign(P[:,0])*np.where(P[:,2]>0,.127,.123),0*cz+.022,P[:,2]-cz];kn/=np.linalg.norm(kn,axis=1)[:,None];mix=mix*(1-hh_)+kn*hh_;mix/=np.linalg.norm(mix,axis=1)[:,None];Wl=at(W);Dl=at(Dd);Dl/=np.linalg.norm(Dl,axis=1)[:,None];Ll=c1(L);AO=ao(P,mix,[Tree(P,f)],60,.60,0.)*c1(CV);AO=np.maximum(AO,.60*ss(.30,.20,P[:,1]));z0=np.zeros(len(vm));parts=[(P[vm],mix[vm],Dl[vm],Ll[vm],AO[vm],uv,Wl[vm],z0,I,c1(under)[vm],np.maximum(c1(hf),c1(inn))[vm],c1(bare)[vm])]
        ve,ne,ue,te=eyes(16 if li==0 else 10 if li==1 else 6);k=len(ve);z=np.zeros(k);parts.append((ve,ne,ne*0+[0,0,1],z,z+1,ue,one('Head',k),z+1,te,z,z,z));o=0;TT=[]
        for q in parts:TT.append(q[8]+o);o+=len(q[0])
        nb=len(parts[0][8]);Pa,Na,Da,La,Oa,Ua,Wa,Ma=[np.concatenate([q[j] for q in parts]) for j in range(8)];EW,X1,X2=[np.concatenate([q[j] for q in parts]) for j in(9,10,11)];TT=np.vstack(TT);bo,bw=top4(Wa);s8=lambda v:np.round(np.clip(v,-1,1)*127).astype(np.int8);u8=lambda v:np.round(np.clip(v,0,1)*255).astype(np.uint8)
        out['lod'].append(dict(n=len(Pa),body=nb*3,us=16,ps=15000,P=b64(np.round(Pa*15000).astype('<i2').T.copy()),N=b64(s8(Na).T.copy()),D=b64(s8(Da).T.copy()),E=b64(np.c_[u8(np.sqrt(np.clip(La/LM,0,1))),u8(Oa),Ma.astype(np.uint8),u8(EW)].T.copy()),X=b64(np.c_[u8(X1),u8(X2)].T.copy()),U=b64(np.round(np.clip(Ua/16,0,1)*65535).astype('<u2').T.copy()),B=b64(bo.T.copy()),W=b64(bw.T.copy()),I=b64(TT.astype('<u2'))));print('  лёгкая',n,'граней',len(TT),'точек',len(Pa),'лист, м',Ua[:len(parts[0][0])].max(0).round(2),round(time.time()-t0,1),flush=True)
        if li==0:hi=(P,f,mix,Ll,AO,c1(bare),ve,te,c1(under),c1(hf))
    out['jal']=jal(X,T,W);json.dump(out,open('jylqy2.json','w'),separators=(',',':'));print('jylqy2.json',len(json.dumps(out))//1024,'КБ',round(time.time()-t0,1))
    P,f,Nn,Ll,AO,no,ve,te,un,hm=hi;col=np.c_[Ll/.05,AO,np.maximum(no,un*.7)];col[hm>.5]=[.2,.15,.12];V2=np.vstack([P,ve]);T2=np.vstack([f,te+len(P)]);C2=np.vstack([col,np.tile([.1,.06,.04],(len(ve),1))]);c=H(.26,-.09);I=[view(V2,T2,e,t,fv,800,660,col=C2) for e,t,fv in(((6.5,1.5,.1),(0,1.02,.2),24),((4.2,1.8,4.9),(0,1.0,.2),24),(c+np.array([1.5,.2,1.2]),c,20),(c+np.array([1.9,.0,.1]),c,20),((1.3,.5,1.7),(.1,.25,.57),22),((1.2,.5,-1.9),(.1,.3,-.6),22))];cv2.imwrite('pre/jun.jpg',sheet(I,3),[1,90])
# ---- грива, чёлка, хвост: пряди ----
def jal(X,T,W):
    rng=np.random.default_rng(52);tr=Tree(X,T);zz=np.linspace(.36,1.10,75)
    yc=[]
    for z in zz:
        r,i,_,_=tr.ray(np.array([[.0015,2.2,z]]),np.array([[0,-1.,0]]),3.);yc.append(2.2-r[0] if i[0]>=0 else np.nan)
    yc=np.array(yc);yc=np.convolve(np.pad(yc,3,mode='edge'),np.ones(7)/7,'valid');crest=np.c_[0*zz,yc,zz];tg=np.gradient(crest,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None];up=np.c_[0*zz,tg[:,2],-tg[:,1]];cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(crest,axis=0),axis=1))]
    def halfw(p,u):
        """полуширина тела там, где висит прядь: по отвесу вниз от гребня; берём наибольшую рядом, чтобы волос не тонул"""
        o=[]
        for d in(.025,.05,.10,.15,.25,.35):
            best=0
            for dz in((-.03,0,.03) if p[2]<.86 else (-.03,0,.04,.08,.12)):
                r,i,_,_=tr.ray(np.array([p+np.array([.6,-d,dz])]),np.array([[-1.,0,0]]),.62);best=max(best,.6-r[0] if i[0]>=0 else 0)
            o.append(best)
        return np.array(o)
    HW=np.array([halfw(p,u) for p,u in zip(crest,up)]);print('гребень, м',cum[-1].round(2),'полуширины у холки',HW[4].round(3),'посередине',HW[40].round(3),'у затылка',HW[68].round(3))
    def near_w(p):
        _,i,a,b=tr.near(np.array([p]));return tr.at(i,a,b,W)[0]
    out=[]
    for li,(nm,nf,nt,sg) in enumerate(((112,20,60,9),(50,10,28,6),(20,5,14,4))):
        S=[] # списки по вершинам
        def card(rows,idx):S.append((rows,idx))
        K=1 if li==0 else 1.9 if li==1 else 3.6
        # грива: по обе стороны, в несколько рядов
        for side in(1,-1):
            for k in range(nm):
                u=(k+.5+rng.uniform(-.35,.35))/nm;s=cum[3]+u*(cum[-1]-cum[3]-.045);z=np.interp(s,cum,zz);p=np.array([0,np.interp(z,zz,yc),z]);uu=np.array([np.interp(z,zz,up[:,c]) for c in range(3)]);uu/=np.linalg.norm(uu);hw=np.array([np.interp(z,zz,HW[:,c]) for c in range(6)]);ln=np.interp(u,[0,.05,.12,.22,.38,.68,.86,1.],[.045,.10,.20,.34,.45,.47,.37,.22])*rng.uniform(.68,1.24);lay=rng.integers(0,3)/2;wd=rng.uniform(.036,.064)*min(K,2.5)
                x0=side*rng.uniform(-.034,.016);q0=np.array([x0,2.3,z+rng.uniform(-.006,.006)]);r0,i0,_,_=tr.ray(q0[None],np.array([[0,-1.,0]]),3.);root=q0-np.array([0,r0[0]+.004,0]) if i0[0]>=0 else p;card(dict(p=root,n=uu,c=0 if side>0 else 1,ln=ln,wd=wd,hw=(hw[1],hw[3],max(hw[3],hw[5])),lay=lay,r=rng.random(),r2=rng.random(),lift=rng.uniform(.004,.012)*(1 if lay>.2 else .6)+.010*ss(.84,.97,u),w=near_w(p)),sg)
        # чёлка: между ушей вперёд на лоб
        for k in range(nf):
            a=(k+.5)/nf*2-1;p=O+D*HS*rng.uniform(-.030,.022)+N_*HS*(.002)+np.array([a*.030+rng.uniform(-.008,.008),0,0]);r,i,_,_=tr.ray(np.array([p+N_*.2]),-N_[None],.5);p=p+N_*(.2-r[0]) if i[0]>=0 else p;card(dict(p=p-N_*.004,n=N_*np.array([1,1,1]),c=2,ln=.33*rng.uniform(.45,1.1)*(1-.35*abs(a)),wd=rng.uniform(.026,.040)*min(K,2.2),hw=(a*.5+rng.uniform(-.25,.25),max(0,(.012-((p-O)@N_)/HS))/.06*.34,0),lay=rng.integers(0,3)/2,r=rng.random(),r2=rng.random(),lift=rng.uniform(.004,.013),w=np.eye(len(NM))[ID['Head']]),max(3,sg-1))
        # хвост: от репицы пучком вниз, в пояс шире, к концу сходит
        dock=np.array([P_[ID['Tail']]+[0,.040,.010],P_[ID['Tail_3']]+[0,.016,-.004],(0,1.215,-.792),(0,1.08,-.810),(0,.985,-.814)]);ax=np.array([(0,1.33,-.690),(0,1.25,-.770),(0,1.10,-.812),(0,.90,-.825),(0,.70,-.832),(0,.50,-.842),(0,.34,-.852),(0,.22,-.860)])
        tnm=('Tail','Tail_3','Tail_5','Tail_7','Tail_9');ty=[P_[ID[n]][1] for n in tnm]
        for k in range(nt):
            u=((k+.5)/nt)**.9;ph=2.39996*k+rng.uniform(-.3,.3);q=max(0,u*4.05-.15);i=min(3,int(q));root=dock[i]+(dock[i+1]-dock[i])*(q-i);rr=np.interp(u,[0,.4,1],[.040,.033,.020]);root=root+np.array([np.cos(ph)*rr,0,0])+np.array([0,.3*rr*max(0,-np.sin(ph)),-np.sin(ph)*rr*.9]);end=np.interp(u,[0,.5,1],[.42,.28,.24])*rng.uniform(.85,1.25);lay=rng.random();R=rng.uniform(.35,1.)**.5
            rows=[];sgt=sg+2
            for j in range(sgt+1):
                t=j/sgt;yy=root[1]+(end-root[1])*t;cx=np.array([0,yy,np.interp(-yy,-ax[:,1],ax[:,2])]);rad=np.interp(yy,[.22,.35,.55,.80,1.05,1.20,1.33],[.045,.070,.088,.090,.072,.052,.036])*R;g=cx+np.array([np.cos(ph)*rad,0,np.sin(ph)*rad*.72*-1]);b_=ss(0,.35,t);c_=root*(1-b_)+g*b_;c_[1]=yy;rows.append(c_)
            rows=np.array(rows);ww=[]
            for c_ in rows:
                a=np.zeros(len(NM));yy=c_[1]
                if yy>=ty[0]:a[ID['Tail']]=1
                elif yy<=ty[4]:a[ID['Tail_9']]=1
                else:
                    j=[j for j in range(4) if ty[j+1]<=yy<=ty[j]][0];t=(ty[j]-yy)/(ty[j]-ty[j+1]);a[ID[tnm[j]]]=1-t;a[ID[tnm[j+1]]]=t
                ww.append(a)
            card(dict(tail=rows,tw=ww,c=3,ln=abs(root[1]-end),wd=rng.uniform(.030,.048)*min(K,2.2),ph=ph,lay=R,r=rng.random(),r2=rng.random()),sgt)
        Pv=[];Uv=[];Nv=[];Dv=[];Ev=[];Wv=[];I=[];u8=lambda v:int(np.clip(round(v*255),0,255));s8=lambda v:int(np.clip(round((v*.5+.5)*255),0,255))
        for q,n in S:
            o=len(Pv)
            for j in range(n+1):
                t=j/n
                for side in(-1,1):
                    Uv.append((side,t))
                    if q['c']<3:Pv.append(q['p']);Nv.append([s8(v) for v in q['n']]+[q['c']*64+20]);Dv.append([s8(q['hw'][0]) if q['c']==2 else u8(q['hw'][0]/.34),u8(q['hw'][1]/.34),u8(q['hw'][2]/.34),u8(q['lay'])]);Ev.append([u8(q['ln']/.8),u8(q['wd']/.12),u8(q['r']),u8(q['lift']/.06+.0)]);Wv.append(q['w'])
                    else:
                        c_=q['tail'];T_=c_[min(n,j+1)]-c_[max(0,j-1)];T_/=np.linalg.norm(T_);Nn=np.array([np.cos(q['ph']),.12,-np.sin(q['ph'])]);Nn-=(Nn@T_)*T_;Nn/=np.linalg.norm(Nn);Pv.append(c_[j]);Nv.append([s8(v) for v in Nn]+[3*64+20]);Dv.append([s8(v) for v in T_]+[u8(q['lay'])]);Ev.append([u8(q['ln']/1.3),u8(q['wd']/.12),u8(q['r']),u8(q['r2'])]);Wv.append(q['tw'][j])
            for j in range(n):a=o+j*2;I+=[(a,a+1,a+3),(a,a+3,a+2)]
        bo,bw=top4(np.array(Wv));Pv=np.array(Pv);out.append(dict(n=len(Pv),ps=15000,P=b64(np.round(Pv*15000).astype('<i2').T.copy()),U=b64(np.round(np.array(Uv)*127).astype(np.int8).T.copy()),N=b64(np.array(Nv,np.uint8).T.copy()),D=b64(np.array(Dv,np.uint8).T.copy()),E=b64(np.array(Ev,np.uint8).T.copy()),B=b64(bo.T.copy()),W=b64(bw.T.copy()),I=b64(np.array(I).astype('<u2'))));print('  пряди',li,len(S),'точек',len(Pv),'граней',len(I))
    return out
if __name__=='__main__':main()
