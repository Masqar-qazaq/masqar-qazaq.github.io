# кошка: подробная глина -> лёгкие сетки с весами, направлением шерсти, её длиной и развёрткой для прядей → mysyq.json
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from dene import *
from luch import Tree,vnormals
import pyfqmr,xatlas,base64,scipy.sparse as sp,time
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
np.seterr(all='ignore')
def lapm(V,T):
    E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=np.vstack([E,E[:,::-1]]);A=sp.csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(len(V),)*2);A.data[:]=1;return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
S_=lambda x:ss(-1,1,x)
def along(P,C):
    """проекция на ломаную C: путь вдоль неё и расстояние"""
    best=np.full(len(P),9.);s=np.zeros(len(P));L=0
    for k,(a,b) in enumerate(zip(C[:-1],C[1:])):
        d=b-a;l=np.linalg.norm(d);t=(P-a)@d/l/l;t=np.clip(t,-9 if k==0 else 0,9 if k==len(C)-2 else 1);q=np.linalg.norm(P-a-np.clip(t,0,1)[:,None]*d,axis=1);m=q<best;best[m]=q[m];s[m]=L+t[m]*l;L+=l
    return s,best
def grow(T,mask,seed):
    """от затравки по рёбрам, не выходя из маски"""
    n=len(mask);E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=E[mask[E[:,0]]&mask[E[:,1]]];G=sp.csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n));from scipy.sparse.csgraph import connected_components as cc
    _,l=cc(G,directed=False);ok=np.unique(l[seed&mask]);return mask&np.isin(l,ok)
def part(s,knots,w):
    """плавное деление единицы вдоль цепи костей"""
    a=np.array([np.ones(len(s))]+[S_((s-k)/v) for k,v in zip(knots[1:],w[1:])]+[np.zeros(len(s))]);return a[:-1]-a[1:]
def weights(V,T):
    n=len(V);W=np.zeros((n,len(NM)));p=lambda k:PV[ID[k]];x=np.abs(V[:,0]);sg=V[:,0]>=0;y,z=V[:,1],V[:,2];H=V-HO
    # туловище, шея, голова
    C=[p('wolfhound'),p('spine1'),p('spine2'),p('Neck1'),p('Neck2'),p('Neck3'),p('Head')];s,_=along(V,C);K=np.r_[0,np.cumsum([np.linalg.norm(b-a) for a,b in zip(C[:-1],C[1:])])];w=part(s,K,[.02,.020,.045,.022,.013,.014,.014])
    for k,nm in enumerate(('wolfhound','spine1','spine2','Neck1','Neck2','Neck3','Head')):W[:,ID[nm]]=w[k]
    hd=ss(-.040,-.018,H[:,2]-.25*(H[:,1]+.02))*ss(-.090,-.060,H[:,1]);W*=(1-hd)[:,None];W[:,ID['Head']]+=hd
    def limb(names,m,knots,wd,P_):
        for sd,q in(('_L',sg),('_R',~sg)):
            a=part(-P_[:,1],[-k for k in knots],wd)
            for k,nm in enumerate(names):W[q,ID[nm+sd]]+=(a[k]*m)[q]
    # передняя лапа
    ax=np.interp(y,[.0088,.0405,.1187,.1922,.23],[.1001,.0915,.0899,.0900,.0780]);r=np.interp(y,[.03,.12,.17,.20],[.016,.019,.030,.036]);m=ss(.212,.168,y)*np.where(y<.085,1,1-ss(.85,1.25,np.abs(z-ax)/r))*np.where(y<.145,1,ss(.006,.019,x))*(z>.02);W*=(1-m)[:,None];limb(['FrontLeg1','FrontLeg2','FrontLeg3','FrontToe'],m,[.1922,.1187,.0405,.0125],[.02,.016,.010,.006],V)
    sh=ss(.055,.018,np.hypot((y-.205)*.9,z-.074))*ss(.010,.024,x)*(1-m)*.55
    for sd,q in(('_L',sg),('_R',~sg)):W[q]*=(1-sh[q])[:,None];W[q,ID['FrontShoulder'+sd]]+=sh[q]
    # задняя лапа
    ax=np.interp(y,[.0096,.0557,.1171,.165,.21],[-.1290,-.1430,-.1060,-.1040,-.1080]);r=np.interp(y,[.02,.06,.11,.15,.20],[.022,.018,.030,.042,.040]);m=ss(.214,.160,y)*np.where(y<.090,1,1-ss(.9,1.25,np.abs(z-ax)/r))*np.where(y<.135,1,ss(.004,.017,x))*(z<-.02);tl,dt=along(V,[p('Tail1')+np.array([0,.010,.010])]+[p('Tail%d'%i) for i in(1,2,3,4,5)]+[np.array([0,-.113,-.170])]);tail=(dt<.0190)&(x<.0190)&(z<-.134)&((y<.175)|(z<-.150));tail=grow(T,tail,y<-.03);print('хвост',int(tail.sum()),'ниже пяток',int((tail&(x>.0150)&(y<.10)).sum()),flush=True);m=np.where(tail,0,m);W*=(1-m)[:,None];limb(['BackLeg1','BackLeg2','BackLeg3','BackToe'],m,[.1996,.1171,.0557,.0140],[.02,.020,.011,.006],V)
    # хвост
    L=np.linalg.norm;kn=np.r_[0,np.cumsum([L(p('Tail%d'%(i+1))-p('Tail%d'%i)) for i in(1,2,3,4)])]+L(np.array([0,.010,.010]));tw=np.where(tail,ss(-.004,.016,tl),0);W*=(1-tw)[:,None];a=part(tl,np.r_[kn],[.01,.014,.026,.026,.026])
    for k in range(5):W[:,ID['Tail%d'%(k+1)]]+=a[k]*tw
    # уши
    e=ss(.0265,.0370,H[:,1])*ss(.013,.019,x)*(H[:,2]<.012)
    for nm,q in(('ear1_L',sg),('ear1_R',~sg)):W[q]*=(1-e[q])[:,None];W[q,ID[nm]]+=e[q]
    A=lapm(V,T)
    for _ in range(40):W=.5*W+.5*(A@W)
    W=np.maximum(W,0);return W/W.sum(1)[:,None],tail
def comb(V,T,N,tail):
    """куда лежит шерсть и какой она длины (метры, взрослая кошка)"""
    x,y,z=V.T;H=V-HO;n=len(V);D=np.tile([0,-.30,-1.],(n,1));nose=np.array([0,-.006,.058]);hd=ss(-.046,-.014,H[:,2]-.25*(H[:,1]+.02))*ss(-.090,-.060,H[:,1])
    f=H-nose;f/=np.maximum(np.linalg.norm(f,axis=1),1e-6)[:,None];f[:,1]-=.35*ss(.01,-.02,H[:,1]);D=D*(1-hd)[:,None]+f*hd[:,None]
    ear=ss(.030,.040,H[:,1])*(np.abs(x)>.014);D=D*(1-ear)[:,None]+np.array([0,1,-.15])*ear[:,None]
    leg=ss(.165,.120,y)*(H[:,1]<-.05);D=D*(1-leg)[:,None]+np.array([0,-1.,-.10])*leg[:,None]
    paw=ss(.024,.014,y)*(H[:,1]<-.05);D=D*(1-paw)[:,None]+np.array([0,-.5,.9])*paw[:,None]
    D=np.where(tail[:,None],np.array([0,-1.,0.]),D);ch=ss(.07,.11,z)*ss(.215,.17,y)*(1-hd)*(~tail);D=D*(1-ch)[:,None]+np.array([0,-1,-.1])*ch[:,None]
    A=lapm(V,T)
    for _ in range(25):D=.5*D+.5*(A@D)
    D=D-(D*N).sum(1)[:,None]*N;D/=np.maximum(np.linalg.norm(D,axis=1),1e-6)[:,None]
    L=np.full(n,.0125);L=np.where(y>.20,.0110,L);L=L+.0060*ss(.172,.150,y)*(np.abs(z)<.10)*(y>.14);L=L+.0055*ch;nk=ss(-.075,-.045,H[:,2])*(1-hd);L=L+.0020*nk;low=ss(.120,.060,y)*(H[:,1]<-.05);L=L*(1-leg)+(.0058*(1-low)+.0034*low)*leg;L=L*(1-paw)+.0019*paw;L=np.where(tail,.0130,L);th=ss(.16,.10,y)*(z<-.07)*(z>-.15)*(y>.07)*(~tail);L=L+.004*th*(N[:,2]<0)
    fl=.0105*ss(.014,-.020,H[:,2])+.0048;face=ss(.020,.036,H[:,2]);fl=fl*(1-face)+.0022*face;ck=ss(.016,.030,np.abs(x))*ss(.004,-.014,H[:,1])*ss(.030,.004,H[:,2]);fl=fl+.0060*ck;L=L*(1-hd)+fl*hd;L=L*(1-ear)+.0034*ear
    d=np.linalg.norm((np.abs(V*[1,0,0]).sum(1)[:,None]*[1,0,0]+H*[0,1,1])-np.array([.0178,.0030,.0330]),axis=1);L*=ss(.0095,.0165,d)*.9+.1;nz=np.linalg.norm((H-np.array([0,-.0052,.0555]))*[1,1.2,1],axis=1);L*=ss(.0045,.0080,nz)
    for _ in range(6):L=.5*L+.5*(A@L)
    inn=ss(.15,.6,ear)*ss(.05,.45,N[:,2]+.25*np.sign(x)*N[:,0]);inn*=ss(.012,.018,np.abs(x))
    for _ in range(4):inn=.5*inn+.5*(A@inn)
    L=L*(1-.85*inn);return D,L,inn
def thinner(V,T,n,headk=2.1):
    """голове — больше граней: на время упрощения она раздута"""
    H=V-HO;s=1+(headk-1)*ss(-.055,-.010,H[:,2]);Q=HO+H*s[:,None];v,f=Q*100,T
    for g in(6,8,8):
        if len(f)<=n*1.05:break
        m=pyfqmr.Simplify();m.setMesh(np.array(v,np.float64),np.array(f,np.int32));m.simplify_mesh(target_count=n,aggressiveness=g,max_iterations=180,preserve_border=False,verbose=False);v,f,_=m.getMesh()
    v=np.array(v)/100;f=np.array(f).astype(np.int64);ar=np.linalg.norm(np.cross(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]]),axis=1);ok=np.nonzero(ar>1e-10)[0];t=Tree(Q*100,T[ok]);_,i,a,b=t.near(v*100);return f,(ok[i],a,b)
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def top4(W):
    o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1);w=w/w.sum(1)[:,None];w[w<.03]=0;w/=w.sum(1)[:,None];x=np.floor(w*255+.5).astype(int);x[:,0]+=255-x.sum(1);return o.astype(np.uint8),x.astype(np.uint8)
def unwrap(V,T):
    a=xatlas.Atlas();a.add_mesh(V.astype(np.float32),T.astype(np.uint32));co=xatlas.ChartOptions();co.max_cost=8.;co.normal_deviation_weight=.6;co.normal_seam_weight=.3;po=xatlas.PackOptions();po.texels_per_unit=4000.;po.padding=2;po.resolution=0;a.generate(co,po);vm,I,uv=a[0];return vm.astype(int),I.astype(int),uv*[a.width,a.height]/4000. # метры
def eyes(seg=14):
    """глазные яблоки: чаша вперёд, развёртка — куда смотрит точка"""
    V=[];U=[];T=[];N=[];nb=seg;na=7
    for s in(1,-1):
        o=len(V);ax=np.array([s*.30,.02,1.]);ax/=np.linalg.norm(ax);u=np.cross([0,1,0],ax);u/=np.linalg.norm(u);v=np.cross(ax,u);V.append(EYE['c']*[s,1,1]+HO+ax*EYE['r']);N.append(ax);U.append((.5+(0 if s>0 else 1),.5))
        for i in range(1,na+1):
            a=i/na*1.25
            for j in range(nb):t=2*np.pi*j/nb;d=ax*np.cos(a)+(u*np.cos(t)+v*np.sin(t))*np.sin(a);V.append(EYE['c']*[s,1,1]+HO+d*EYE['r']);N.append(d);U.append((.5+.5*np.sin(a)*np.cos(t)+(0 if s>0 else 1),.5+.5*np.sin(a)*np.sin(t)))
        for j in range(nb):T.append((o,o+1+j,o+1+(j+1)%nb))
        for i in range(1,na):
            for j in range(nb):a=o+1+(i-1)*nb+j;b=o+1+(i-1)*nb+(j+1)%nb;T+=[(a,a+nb,b+nb),(a,b+nb,b)]
    return np.array(V),np.array(N),np.array(U)*[.5,1],np.array(T)
def whisk():
    """усы и брови: узкие ленты крест-накрест"""
    rng=np.random.default_rng(4);V=[];N=[];U=[];T=[]
    def one(p,d,l,w,sag):
        d=np.array(d,float);d/=np.linalg.norm(d);side=np.cross(d,[0,1,0]);side/=np.linalg.norm(side);up=np.cross(side,d)
        for e in(side,up):
            o=len(V)
            for i in range(5):
                t=i/4;c=np.array(p)+d*l*t-np.array([0,1,0])*sag*l*t*t;h=w*(1-.8*t)/2
                for g in(-1,1):V.append(c+e*h*g);N.append(up);U.append((t,(g+1)/2))
            for i in range(4):a=o+2*i;T.extend([(a,a+1,a+3),(a,a+3,a+2)])
    for s in(1,-1):
        for r in range(3):
            for k in range(4):
                p=HO+np.array([s*(.0120+.0022*k),-.0125-.0036*r,.0480-.0028*k]);one(p,[s*(1.+.1*k),.30-.28*r+.10*rng.normal(),.28-.34*k],.046+.010*rng.random()-.004*abs(k-1),.00055,.16+.1*rng.random())
        for k in range(2):one(HO+np.array([s*(.0140+.004*k),.0155,.0355]),[s*.5,1.,.35],.024,.00045,.25)
    return np.array(V),np.array(N),np.array(U),np.array(T)
def main():
    t0=time.time();c=whole();V,T=c.mesh((-.062,-.125,-.195),(.062,.345,.240),.0012);N=vnormals(V,T);W,tail=weights(V,T);D,L,inn=comb(V,T,N,tail);print('глина',len(T),round(time.time()-t0,1),flush=True)
    from luch import ao
    tr=Tree(V,T);out=dict(lod=[]);rig=Tree(V,T)
    for n in(7000,2600,900):
        f,(i,a,b)=thinner(V,T,n);at=lambda X:rig.at(i,a,b,X);P=at(V);Nn=vnormals(P,f);vm,I,uv=unwrap(P,f);M=at(N);M=M/np.linalg.norm(M,axis=1)[:,None];mix=.5*Nn+.5*M;mix/=np.linalg.norm(mix,axis=1)[:,None];Wl=at(W);Dl=at(D);Dl/=np.linalg.norm(Dl,axis=1)[:,None];Ll=at(L[:,None])[:,0];O=ao(P,mix,[Tree(P,f)],60,.10,0.);inl=at(inn.astype(float)[:,None])[:,0];O=np.where(P[:,1]<.034,np.maximum(O,.62),O) if 0 else np.maximum(O,.62*ss(.045,.030,P[:,1])*(P[:,2]>-.15))
        mat=np.zeros(len(vm));ear_=np.clip(inl[vm],0,1)
        ve,ne,ue,te=eyes(14 if n>2000 else 8);vw,nw,uw,tw=whisk();parts=[(P[vm],mix[vm],Dl[vm],Ll[vm],O[vm],uv,Wl[vm],mat,I)];EW=[ear_]
        hw=lambda k:np.tile(np.eye(len(NM))[ID['Head']],(k,1));k=len(ve);parts.append((ve,ne,ne*0+[0,0,1],np.zeros(k),np.ones(k),ue,hw(k),np.ones(k),te))
        if n>2000:k=len(vw);parts.append((vw,nw,nw*0+[0,0,1],np.zeros(k),np.ones(k),uw,hw(k),np.full(k,3.),tw))
        EW+=[np.zeros(len(q[0])) for q in parts[1:]];EW=np.concatenate(EW);o=0;TT=[]
        for q in parts:TT.append(q[8]+o);o+=len(q[0])
        nb=len(parts[0][8]);P_,N_,D_,L_,O_,U_,W_,M_=[np.concatenate([q[j] for q in parts]) for j in range(8)];TT=np.vstack(TT);bo,bw=top4(W_);s8=lambda v:np.round(np.clip(v,-1,1)*127).astype(np.int8)
        out['lod'].append(dict(n=len(P_),body=nb*3,P=b64(np.round(P_*40000).astype('<i2').T.copy()),N=b64(s8(N_).T.copy()),D=b64(s8(D_).T.copy()),E=b64(np.c_[np.round(np.clip(L_/.030,0,1)*255),np.round(np.clip(O_,0,1)*255),M_,np.round(EW*255)].astype(np.uint8).T.copy()),U=b64(np.round(np.clip(U_/1.6,0,1)*65535).astype('<u2').T.copy()),B=b64(bo.T.copy()),W=b64(bw.T.copy()),I=b64(TT.astype('<u2'))));print('лёгкая',n,'граней',len(TT),'точек',len(P_),'лист, м',U_[:len(parts[0][0])].max(0).round(3),round(time.time()-t0,1),flush=True)
        if n==7000:hi=(P,f,mix,Ll,O,Dl)
    json.dump(out,open('/home/claude/mysyq/mysyq.json','w'),separators=(',',':'));print('mysyq.json',len(json.dumps(out))//1024,'КБ')
    P,f,Nn,Ll,O,Dl=hi;col=np.c_[Ll/.02,O,Dl[:,1]*.5+.5];I=[view(P,f,e,(0,.18,.03),22,620,520,col=col) for e in((.9,.35,.45),(0,.25,1.1),(-.7,.55,-.6))];cv2.imwrite('pre/jun.jpg',sheet(I,3),[1,90])
if __name__=='__main__':main()
