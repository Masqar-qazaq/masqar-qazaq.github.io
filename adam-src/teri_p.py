# кожа палуана → лёгкая сетка торса, рук, шеи и кистей и один лист 1024: цвет с фотографии кожи MakeHuman, мышцы подчёркнуты. python3 teri_p.py
from teri import *
import pyfqmr,pickle,time
from pisir import unwrap,uvrast,thin_border,vnormals,spread
from figura import SK_,bodyw
from kozgal import ID,NM
import scipy.sparse as sp
t0=time.time();S=1024;d=np.load('/home/claude/adam/paluan_hi.npz');V0,T,C=d['V'],d['T'].astype(np.int64),d['UV'];hand=d['hand'];n=len(V0)
E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=np.vstack([E,E[:,::-1]]);A=sp.csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n));A.data[:]=1;L=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def lap(X,it):
    X=X.copy()
    for _ in range(it):X=.5*X+.5*(L@X)
    return X
# край не трогаем: там шов с головой и пояс
cnt={};be=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);u,c=np.unique(be,axis=0,return_counts=True);rim=np.zeros(n);rim[u[c==1].ravel()]=1;far=1-np.clip(lap(rim[:,None],60)[:,0]*6,0,1)
N=vnormals(V0,T);sm1,sm2=lap(V0,40),lap(V0,260);d1=((V0-sm1)*N).sum(1);d2=((sm1-sm2)*N).sum(1);body=(1-np.clip(lap(hand[:,None],30)[:,0]*1.5,0,1))*far
# мышцы: вдвое заметнее, чем у модели, но не больше 7 мм
V=V0+N*(np.clip(d1*1.1+d2*.55,-.007,.007)*body)[:,None];N=vnormals(V,T);cav=lap(((V-lap(V,26))*N).sum(1)[:,None],4)[:,0]
# шея сверху сходит внутрь шеи головы
pv=SK_['B']['p']['piv'];top=V[:,1]-(1.560+(.052-V[:,2])*.62);k=ss(-.030,.0,top)*(V[:,1]>1.45);ax=np.array([0,0,float(pv[ID['neck']][2])+.012]);V=V-np.c_[V[:,0],0*V[:,1],V[:,2]-ax[2]]*(k*.17)[:,None]
def part(mask,target,border=True):
    f=T[mask[T].all(1)];u_,i=np.unique(f,return_inverse=True);v,g=thin_border(V[u_],i.reshape(-1,3),target);return v,g
tr=Tree(V,T);hm=hand>.5;bm=~hm
# точки шва между кистью и предплечьем должны быть у обеих
ring=np.zeros(n,bool);x=T[hm[T].any(1)&bm[T].any(1)];ring[x.ravel()]=1
out=[]
for lod,(nb,nh) in enumerate(((3000,560),(900,200))):
    P=[part(bm|ring,nb)]
    for s in(1,-1):P.append(part((hm|ring)&(V[:,0]*s>0),nh))
    out.append(P);print('сетка',lod,[len(p[1]) for p in P],round(time.time()-t0,1),flush=True)
P=out[0];uvs,mm=unwrap([(P[0][0],P[0][1],1.),(P[1][0],P[1][1],1.35),(P[2][0],P[2][1],1.35)],S,5)
def join(P,uvs):
    VV=[];TT=[];UU=[];PI=[];o=0
    for i,((v,f),(vm,I,uv)) in enumerate(zip(P,uvs)):VV.append(v[vm]);UU.append(uv);TT.append(I+o);PI.append(np.full(len(vm),i));o+=len(vm)
    return np.vstack(VV),np.vstack(TT),np.vstack(UU),np.concatenate(PI)
X,F,U,pi=join(P,uvs)
def weldn(X,F):
    f=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]);K=np.round(X*4000).astype(np.int64);_,g=np.unique(K,axis=0,return_inverse=True);g=g.ravel();M=np.zeros((g.max()+1,3))
    for a in range(3):
        for b in range(3):M[:,b]+=np.bincount(g[F[:,a]],f[:,b],len(M))
    return (M/np.maximum(np.linalg.norm(M,axis=1),1e-12)[:,None])[g]
# лист: точка листа → место на подробной коже → цвет фотографии
tid=np.full((S,S),-1,np.int64);ba=np.zeros((S,S));bb=np.zeros((S,S));uvrast(U.astype(float),F,S,tid,ba,bb,0);m=tid>=0;t=F[tid[m]];a,b=ba[m][:,None],bb[m][:,None];Q=X[t[:,0]]*a+X[t[:,1]]*b+X[t[:,2]]*(1-a-b);_,i_,u_,v_=tr.near(Q);w=np.stack([1-u_-v_,u_,v_],1);uvp=(C[i_]*w[...,None]).sum(1);K=dict(young='young_asian_male',mid='middleage_asian_male')[sys.argv[1] if len(sys.argv)>1 else 'mid'];im=np.asarray(Image.open(SKP+'skins/'+SK[K]).convert('RGB'),np.float32)/255.;h_,w_=im.shape[:2];print('снимок',K,im.shape)
col=srgb(np.stack([nd.map_coordinates(cv2.GaussianBlur(im[:,:,q],(0,0),.8),[(1-uvp[:,1])*h_-.5,uvp[:,0]*w_-.5],order=1,mode='nearest') for q in range(3)],1).clip(0,1))
cv=(cav[T[i_]]*w).sum(1);Nq=(N[T[i_]]*w[...,None]).sum(1);Nq/=np.linalg.norm(Nq,axis=1)[:,None];o=ao(Q,Nq,[tr],28,.16,.0,bias=.002);sh=1+np.where(cv<0,.36*np.tanh(cv/.0021),.10*np.tanh(cv/.0020));shade=(sh*(.55+.45*o))[:,None];col=col*shade**np.array([.80,1.,1.08])
tan=np.array([.70,.58,.50]);tex=np.zeros((S,S,3));tex[m]=col*tan;tex=spread(tex,m);tex=np.round(enc(tex.clip(0,1))*255).astype(np.uint8);Image.fromarray(tex).save('/home/claude/adam/t_paluan.png')
nk=(Q[:,1]>1.50)&(Q[:,1]<1.545)&(pi[t[:,0]]==0);ref=(col[nk]/shade[nk]).mean(0);print('шея на снимке',ref.round(3))
# дальняя сетка ложится на тот же лист: берём развёртку ближайшей точки ближней, по кускам
P1=out[1];U1=[]
import xatlas
lo=[]
for i,(v,f) in enumerate(P1):
    # у дальней — свои швы: режем её по швам ближней сетки нельзя, поэтому каждому треугольнику — развёртка его середины
    M=(pi[F[:,0]]==i);Fi=F[M];ti=Tree(X,Fi);c=v[f].mean(1);_,ic,_,_=ti.near(c);
    # остров развёртки середины
    g=np.arange(len(X));
    lo.append((v,f,ic,Fi))
import networkx as nx
Gx=nx.Graph();Gx.add_edges_from(F[:,[0,1]].tolist());Gx.add_edges_from(F[:,[1,2]].tolist());isl=np.zeros(len(X),int)
for j,cc in enumerate(nx.connected_components(Gx)):isl[list(cc)]=j
VV=[];UU=[];TT=[];PI=[];key={}
for i,(v,f,ic,Fi) in enumerate(lo):
    IT={}
    for j in np.unique(isl[Fi[:,0]]):IT[j]=Tree(X,Fi[isl[Fi[:,0]]==j]);
    for q,(fa,j) in enumerate(zip(f,isl[Fi[ic][:,0]])):
        r=[]
        for a_ in fa:
            kk=(i,int(a_),int(j))
            if kk not in key:
                _,x,y,z=IT[j].near(v[a_][None]);key[kk]=len(VV);VV.append(v[a_]);UU.append(IT[j].at(x,y,z,U)[0]);PI.append(i)
            r.append(key[kk])
        TT.append(r)
X1,U1,F1,pi1=np.array(VV),np.array(UU),np.array(TT),np.array(PI);print('ближняя',len(X),len(F),'дальняя',len(X1),len(F1),round(time.time()-t0,1))
def wts(X,pi):
    W=bodyw('p',X,k=5);return W
pickle.dump(dict(lod=[dict(V=X,T=F,U=U,N=weldn(X,F),W=wts(X,pi)),dict(V=X1,T=F1,U=U1,N=weldn(X1,F1),W=wts(X1,pi1))],ref=ref,tan=tan),open('/home/claude/adam/teri_p.pkl','wb'));print('готово',round(time.time()-t0,1))
