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
pv=SK_['B']['p']['piv'];top=V[:,1]-(1.562+(.052-V[:,2])*.44);k=ss(-.012,.0,top)*(V[:,1]>1.45);ax=np.array([0,0,float(pv[ID['neck']][2])+.012]);V=V-np.c_[V[:,0],0*V[:,1],V[:,2]-ax[2]]*(k*.10)[:,None]
def part(mask,target,border=True):
    f=T[mask[T].all(1)];u_,i=np.unique(f,return_inverse=True);v,g=thin_border(V[u_],i.reshape(-1,3),target,wall=.016,eps=.004);return v,g
tr=Tree(V,T);hm=hand>.5;bm=~hm
# точки шва между кистью и предплечьем должны быть у обеих
ring=np.zeros(n,bool);x=T[hm[T].any(1)&bm[T].any(1)];ring[x.ravel()]=1
def loops(F):
    e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);S_={(int(a),int(b)) for a,b in e};nx_={a:b for a,b in S_ if(b,a) not in S_};out_=[];seen=set()
    for a in list(nx_):
        if a in seen:continue
        l=[a];seen.add(a);b=nx_[a]
        while b!=a and b in nx_ and b not in seen:l.append(b);seen.add(b);b=nx_[b]
        if len(l)>4:out_.append(l)
    return out_
def zip_(A,H):
    # край предплечья сшиваем с краем кисти точка в точку: шва не видно, при сгибе ничего не расходится
    Va,Fa=A;Vh,Fh=H;lh=max(loops(Fh),key=len);ch=Vh[lh].mean(0);la=min(loops(Fa),key=lambda l:np.linalg.norm(Va[l].mean(0)-ch));sd='_l' if ch[0]>0 else '_r';ax=pv[ID['larm'+sd]]-pv[ID['hand'+sd]];ax=ax/np.linalg.norm(ax)
    Va=Va.copy();_,i_,x,y=tr.near(Va[la]+ax*.009);Va[la]=tr.at(i_,x,y,V);e1=np.cross(ax,[0,0,1.]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1)
    def ang(P):q=P-ch;return np.arctan2(q@e2,q@e1)
    def order(l,P):
        t=ang(P[l]);d=np.sum(np.angle(np.exp(1j*np.diff(np.r_[t,t[0]]))));l=list(l) if d>0 else list(l)[::-1];t=ang(P[l]);k=int(np.argmin(t));return l[k:]+l[:k]
    la=order(la,Va);lh=order(lh,Vh);k=int(np.argmin(np.linalg.norm(Vh[lh]-Va[la[0]],axis=1)));lh=lh[k:]+lh[:k];o=len(Va);Z=np.vstack([Va,Vh[lh]]);h=[o+i for i in range(len(lh))];ta=np.unwrap(ang(Va[la]));th=np.unwrap(ang(Vh[lh]));na,nb_=len(la),len(h);i=j=0;Q=[]
    while i<na or j<nb_:
        a0,b0=la[i%na],h[j%nb_];a1,b1=la[(i+1)%na],h[(j+1)%nb_]
        if j>=nb_ or(i<na and np.linalg.norm(Z[a1]-Z[b0])<=np.linalg.norm(Z[b1]-Z[a0])):Q.append((a0,a1,b0));i+=1
        else:Q.append((a0,b1,b0));j+=1
    Q=np.array(Q);nq=np.cross(Z[Q[:,1]]-Z[Q[:,0]],Z[Q[:,2]]-Z[Q[:,0]]);c=Z[Q].mean(1)-ch;c=c-np.outer(c@ax,ax);flip=(nq*c).sum()<0
    if flip:Q=Q[:,::-1]
    bad=int((((nq*c).sum(1)*(-1 if flip else 1))<0).sum());print('  запястье',sd,'край',na,nb_,'вывернутых',bad,'длина, мм',np.round([np.linalg.norm(Z[Q[:,0]]-Z[Q[:,1]],axis=1).max()*1000],1));return Z,np.vstack([Fa,Q])
out=[]
for lod,(nb,nh) in enumerate(((3000,560),(900,200))):
    P=[part(bm|ring,nb)]
    for s in(1,-1):P.append(part((hm|ring)&(V[:,0]*s>0)&~(bm&~ring),nh))
    for i in(1,2):P[0]=zip_(P[0],P[i])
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
cv=(cav[T[i_]]*w).sum(1);Nq=(N[T[i_]]*w[...,None]).sum(1);Nq/=np.linalg.norm(Nq,axis=1)[:,None];o=ao(Q,Nq,[tr],28,.16,.0,bias=.002);sh=1+np.where(cv<0,.20*np.tanh(cv/.0026),.07*np.tanh(cv/.0020));shade=(sh*(.70+.30*o))[:,None];col=col*shade**np.array([.80,1.,1.08])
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
    W=bodyw('p',X,k=5);l_=[ID[n_+s_] for n_ in('thigh','calf','foot','toe') for s_ in('_l','_r')];t_=pi==0;W[t_,ID['pelvis']]+=W[np.ix_(t_,l_)].sum(1);W[np.ix_(t_,l_)]=0;return W # под кушаком кожа держится за таз
pickle.dump(dict(lod=[dict(V=X,T=F,U=U,N=weldn(X,F),W=wts(X,pi)),dict(V=X1,T=F1,U=U1,N=weldn(X1,F1),W=wts(X1,pi1))],ref=ref,tan=tan),open('/home/claude/adam/teri_p.pkl','wb'));print('готово',round(time.time()-t0,1))
