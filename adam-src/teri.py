# кожа головы: фотография кожи MakeHuman, развёрнутая экономно (лицу — больше места), брови, загар, затенение
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from bas_b import *
from PIL import Image
AW_,AH_=1024,512
SKP='/home/claude/ext/vidya-hub_makehuman-core/data/'
SK=dict(old_asian_male='old_asian_male/old_lightskinned_male_diffuse2.png',middleage_asian_male='middleage_asian_male/middleage_lightskinned_male_diffuse2.png',young_asian_male='young_asian_male/young_lightskinned_male_diffuse3.png',old_asian_female='old_asian_female/old_lightskinned_female_diffuse2.png',middleage_asian_female='middleage_asian_female/middleage_lightskinned_female_diffuse2.png',young_asian_female='young_asian_female/young_lightskinned_female_diffuse3.png')
VC=.4835
# середина листа — лицо; дальше к затылку сжимаем
_a=np.array([0,.118,.20,.345]);_b=np.array([0,.275,.40,.50]);_c=np.array([.636,.775,.80,.998]);_d=np.array([0.,.20,.245,1.])
def to_atlas(uv):
    s=uv[:,1]-VC;return np.c_[.5+np.sign(s)*np.interp(np.abs(s),_a,_b),np.interp(uv[:,0],_c,_d)]
def from_atlas(x,y):
    s=x-.5;return np.interp(y,_d,_c),VC+np.sign(s)*np.interp(np.abs(s),_b,_a)
_X,_Y=np.meshgrid((np.arange(AW_)+.5)/AW_,(np.arange(AH_)+.5)/AH_);_U,_V=from_atlas(_X,_Y)
def srgb(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def enc(x):return np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
def necksample(k,tex):
    # шея берёт цвет с того же снимка, но с листа тела
    im=np.asarray(Image.open(SKP+'skins/'+SK[k]).convert('RGB'),np.float32)/255.;h,w=im.shape[:2];U=on(SU);nk=on(ISN.astype(float)[:,None])[:,0]>.5;c=np.stack([nd.map_coordinates(cv2.GaussianBlur(im[:,:,q],(0,0),1.2),[(1-U[nk,1])*h-.5,U[nk,0]*w-.5],order=1,mode='nearest') for q in range(3)],1);tex[_jj[nk],_ii[nk]]=srgb(c);return nk
def photo(k):
    im=np.asarray(Image.open(SKP+'skins/'+SK[k]).convert('RGB'),np.float32)/255.;h,w=im.shape[:2];im=cv2.GaussianBlur(im,(0,0),.6);return srgb(cv2.remap(im,(_U*w-.5).astype(np.float32),((1-_V)*h-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1))
@njit(cache=True)
def rasttex(X,Y,UU,T,w,h,out,wt,tex):
    H,W=tex.shape[:2]
    for t in range(len(T)):
        a,b,c=T[t];ar=(X[b]-X[a])*(Y[c]-Y[a])-(X[c]-X[a])*(Y[b]-Y[a])
        if abs(ar)<1e-9:continue
        for j in range(max(0,int(min(Y[a],Y[b],Y[c]))),min(h-1,int(max(Y[a],Y[b],Y[c]))+1)+1):
            for i in range(max(0,int(min(X[a],X[b],X[c]))),min(w-1,int(max(X[a],X[b],X[c]))+1)+1):
                px=i+.5;py=j+.5;u=((X[b]-px)*(Y[c]-py)-(X[c]-px)*(Y[b]-py))/ar;v=((X[c]-px)*(Y[a]-py)-(X[a]-px)*(Y[c]-py))/ar;q=1-u-v
                if min(u,v,q)<-1e-4:continue
                s=UU[a,0]*u+UU[b,0]*v+UU[c,0]*q;r=1-(UU[a,1]*u+UU[b,1]*v+UU[c,1]*q);x=min(W-1,max(0,int(s*W)));y=min(H-1,max(0,int(r*H)));A=tex[y,x,3]
                if A>wt[j,i]:
                    wt[j,i]=A
                    for k in range(3):out[j,i,k]=tex[y,x,k]
SUA=to_atlas(SU)
_vh=HH['er']['V'][SV][ISN];_y0,_y1=_vh[:,1].min(),_vh[:,1].max();_zc=float(HH['er']['neck'][2])+.004
_ang=np.arctan2(np.abs(_vh[:,0]),_vh[:,2]-_zc)/np.pi
SUA[ISN]=np.c_[.006+.250*_ang,.995-.098*(_vh[:,1]-_y0)/(_y1-_y0)]
def surf(h):
    # точки листа -> место на голове (для загара, бровей, теней)
    V=HH[h]['V'][SV];return V
_tid=np.full((AH_,AW_),-1,np.int64);_ba=np.zeros((AH_,AW_));_bb=np.zeros((AH_,AW_))
def _rast():
    U=np.c_[SUA[:,0]*AW_,SUA[:,1]*AH_]
    @njit(cache=False)
    def go(U,T,w,h,tid,ba,bb):
        for t in range(len(T)):
            a,b,c=T[t];ar=(U[b,0]-U[a,0])*(U[c,1]-U[a,1])-(U[c,0]-U[a,0])*(U[b,1]-U[a,1])
            if abs(ar)<1e-12:continue
            for j in range(max(0,int(min(U[a,1],U[b,1],U[c,1]))-1),min(h-1,int(max(U[a,1],U[b,1],U[c,1]))+1)+1):
                for i in range(max(0,int(min(U[a,0],U[b,0],U[c,0]))-1),min(w-1,int(max(U[a,0],U[b,0],U[c,0]))+1)+1):
                    px=i+.5;py=j+.5;u=((U[b,0]-px)*(U[c,1]-py)-(U[c,0]-px)*(U[b,1]-py))/ar;v=((U[c,0]-px)*(U[a,1]-py)-(U[a,0]-px)*(U[c,1]-py))/ar
                    if min(u,v,1-u-v)>-1e-6:tid[j,i]=t;ba[j,i]=u;bb[j,i]=v
    go(U,ST,AW_,AH_,_tid,_ba,_bb)
_rast();M_=_tid>=0;_jj,_ii=np.nonzero(M_);TT_=ST[_tid[M_]];BA=_ba[M_][:,None];BB=_bb[M_][:,None]
def on(X):return X[TT_[:,0]]*BA+X[TT_[:,1]]*BB+X[TT_[:,2]]*(1-BA-BB)
def sheet_(v,bg=0.):
    # значения половины листа -> весь лист (вторая половина зеркальна)
    v=np.asarray(v,float);im=np.full((AH_,AW_)+v.shape[1:],float(bg));im[M_]=v;m=M_.copy();fl=im[:,::-1];mf=m[:,::-1];im=np.where((~m&mf)[(...,)+(None,)*(im.ndim-2)],fl,im);m|=mf;return spread(im,m),m
def brows(h,col,tex,wt,gain=1.):
    b=HH[h]['brow'];im=np.asarray(Image.open(SKP+f"eyebrows/eyebrow{b['n']:03d}/eyebrow{b['n']:03d}.png").convert('RGBA'),np.float64)/255.;V=HH[h]['V'][SV];t=Tree(V,ST);P=b['V'].copy();sg=np.where(P[:,0]<0,-1,1);P[:,0]=np.abs(P[:,0]);d,i,u,v=t.near(P);U=t.at(i,u,v,SUA);U[:,0]=np.where(sg<0,1-U[:,0],U[:,0])
    key={};T=[];Q=[]
    for f,g in zip(b['F'],b['FU']):
        q=[]
        for a,c in zip(f,g):q.append(key.setdefault((a,c),len(key)))
        for k in range(1,len(q)-1):T.append((q[0],q[k],q[k+1]))
    K=list(key);X=np.array([U[a] for a,_ in K]);W_=np.array([b['uv'][c] for _,c in K]);im=cv2.GaussianBlur(im,(0,0),im.shape[0]/700.);rasttex(X[:,0]*AW_,X[:,1]*AH_,W_,np.array(T),AW_,AH_,tex,wt,im)
def make(h,tan=(1,1,1),brow=(.05,.032,.022),bgain=1.,lips=.0,grey=0.,stub=0.,blush=0.,crop=0.,save=True,full=0.):
    im=photo(HH[h]['skin']);nk_=necksample(HH[h]['skin'],im);X=on(HH[h]['V'][SV]);Nn=on(HH[h]['N'][SV]);Nn/=np.linalg.norm(Nn,axis=1)[:,None];e=HH[h]['eye']['l']['c'];H=HH[h];s=(H['top']-e[1])/.115
    y=(X[:,1]-e[1])/s;x=np.abs(X[:,0])/s;z=(X[:,2]-e[2])/s
    mm=M_|M_[:,::-1];im=np.where((M_[:,::-1]&~M_)[...,None],im[:,::-1] if False else im,im);im=spread(im,mm)
    lip=np.exp(-((y+.0625)/.0115)**2-(x/.0245)**2)*ss(-.02,.0,z);L,_=sheet_(lip);L=L[...,None];lum=(im@np.array([.3,.55,.15]))[...,None];base=im[int(AH_*.72):int(AH_*.80),int(AW_*.40):int(AW_*.45)].mean((0,1));im=im*(1-L*lips)+(lum*base/ (base@np.array([.3,.55,.15])))*L*lips
    im=im*np.array(tan)
    if blush:
        B,_=sheet_(np.exp(-((y+.030)/.026)**2-((x-.045)/.028)**2)*.6*ss(-.06,-.02,z));im=im*(1+blush*B[...,None]*np.array([.10,-.22,-.20]))
    if stub:
        yb=-.060+.030*ss(.028,.068,x);S,_=sheet_(np.clip(ss(yb+.012,yb-.010,y)*ss(-.112,-.070,z)*ss(-.150,-.118,y)+.9*np.exp(-((y+.0475)/.0060)**2-(x/.026)**4)*ss(-.02,.0,z),0,1)*(1-np.clip(lip*1.3,0,1)));rng=np.random.default_rng(4);n=cv2.GaussianBlur(rng.random((AH_,AW_)),(0,0),.7);n=(n-n.mean())/n.std();im=im*(1-stub*S[...,None]*(.55+.25*n[...,None])*np.array([.75,.70,.62]))
    if crop:
        # коротко стриженная голова: линия волос от виска к уху и за ним, волоски зерном
        hl=-.058+.62*np.maximum(0,y-.016);fr=ss(.004,-.006,z-hl)*ss(-.028,-.012,y);bk=ss(-.092,-.104,z)*ss(-.060,-.040,y);hm=np.clip(np.maximum(fr,bk),0,1)*(1-ss(.0,.004,z)*0);hm=np.maximum(hm,full*ss(.050,.082,y+.30*np.maximum(0,x-.030)+.010*np.sin(x*160))) if full else hm;S,_=sheet_(hm);rng=np.random.default_rng(9);n=cv2.GaussianBlur(rng.random((AH_,AW_)),(0,0),.65);n=(n-n.mean())/n.std();n2=cv2.GaussianBlur(rng.random((AH_,AW_)),(0,0),2.2);n2=(n2-n2.mean())/n2.std();k=np.clip(S*(1+.10*n2)*(.80+.20*n),0,1)[...,None]*crop;hc=np.array([.030,.024,.021]) if grey<.5 else np.array([.24,.225,.205]);im=im*(1-k)+hc*k
    tex=np.zeros((AH_,AW_,3));wt=np.zeros((AH_,AW_));brows(h,None,tex,wt);wt=np.clip(cv2.GaussianBlur(np.clip(wt*bgain,0,1),(0,0),1.1)*1.5,0,1)[...,None];rng=np.random.default_rng(2);g=cv2.GaussianBlur(rng.random((AH_,AW_)),(0,0),.8);g=np.clip((g-g.mean())/g.std()*.12+.90,0,1)[...,None];bc=np.array(brow)*(1-grey*g)+np.array([.31,.265,.215])*grey*g;im=im*(1-wt)+bc*wt
    # собственные тени лица: глазницы, ноздри, под носом, за ухом
    V=H['V'];F2=np.array([(a,b,c) for f in FQ for a,b,c in((f[0],f[1],f[2]),(f[0],f[2],f[3]))]);t=Tree(V,F2);sel=(_jj%2==0)&(_ii%2==0);o=ao(X[sel],Nn[sel],[t],36,.12,.0,bias=.0012);A=np.zeros((AH_//2,AW_//2));W_=np.zeros((AH_//2,AW_//2),bool);A[_jj[sel]//2,_ii[sel]//2]=o;W_[_jj[sel]//2,_ii[sel]//2]=1;f=W_[:,::-1];A=np.where(~W_&f,A[:,::-1],A);W_|=f;A=cv2.resize(cv2.GaussianBlur(spread(A,W_),(0,0),.8),(AW_,AH_));A=np.clip(A,0,1)[...,None]
    im=im*A**np.array([.55,.85,.95]);u=np.round(enc(im.clip(0,1))*255).astype(np.uint8)
    if save:Image.fromarray(u).save(f'/home/claude/adam/t_{h}.png')
    return u
TAN=dict(keng=dict(crop=.74,tan=(0.78, 0.65, 0.56),lips=.5,bgain=1.55,stub=0.4,blush=.45),uzyn=dict(crop=.68,tan=(0.62, 0.5, 0.42),lips=.6,bgain=1.70,stub=0.7,blush=.45),myqty=dict(crop=.76,tan=(0.68, 0.56, 0.47),lips=.55,bgain=1.80,stub=0.62,blush=.45),jas=dict(crop=.82,tan=(0.84, 0.73, 0.65),lips=.4,bgain=1.50,stub=0.1,blush=.45),jigit=dict(crop=.80,tan=(0.8, 0.69, 0.61),lips=.45,bgain=1.60,stub=0.2,blush=.45),er=dict(crop=.72,tan=(0.7, 0.58, 0.5),lips=.55,bgain=1.65,stub=0.58,blush=.45),batyr=dict(crop=.78,tan=(0.66, 0.57, 0.5),lips=.6,bgain=1.75,stub=.55,blush=.45),ata=dict(crop=.55,tan=(1.0,.96,.92),lips=.35,bgain=1.55,grey=.95),ata2=dict(crop=.5,tan=(.94,.92,.88),lips=.3,bgain=1.55,grey=.8),zha=dict(tan=(.88,.77,.69),bgain=1.7,blush=.7,lips=.75),ana=dict(tan=(.86,.76,.68),bgain=1.45,blush=.8),kelin=dict(tan=(.90,.80,.73),bgain=1.40,blush=1.),aje=dict(tan=(.92,.86,.80),bgain=.9,grey=.6,blush=.3),ul=dict(crop=.62,tan=(.80,.67,.57),bgain=1.,blush=.9),qyz=dict(crop=.78,tan=(.88,.77,.69),bgain=.95,blush=1.2))
if __name__=='__main__':
    t0=time.time()
    for h in(sys.argv[1:] or TAN):make(h,**TAN[h]);print(h,round(time.time()-t0,1),flush=True)
