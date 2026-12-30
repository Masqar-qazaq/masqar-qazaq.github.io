# веса костей: от прежней лошади (скелет и движения те же), сглаженные; голова — к положению скелета
import sys;sys.path[:0]=['/home/claude/janly','/home/claude/mal/py']
from at import *
from rig import *
from scipy.spatial import cKDTree
r=pony();ID=r.id;NB=len(r.names);HP='Horse_'
def dense():
    b=r.soup()[0];P=b['P'];W=np.zeros((len(P),NB))
    for i,w in enumerate(b['W']):
        for j,x in w:W[i,j]+=x
    A=[];B=[];rng=np.random.default_rng(1)
    for t in b['T']:
        a,b_,c_=P[t];n=max(3,int(np.linalg.norm(np.cross(b_-a,c_-a))/2/.00012));u=rng.random((n,2));m=u.sum(1)>1;u[m]=1-u[m];w=np.c_[1-u.sum(1),u];A.append(w@P[t]);B.append(w@W[t])
    return np.vstack(A),np.vstack(B)
_P,_W=dense();_K=cKDTree(_P)
def raw(V,k=40,r0=.030):
    d,i=_K.query(V,k=k);w=1/(d+r0*.25)**2;w/=w.sum(1)[:,None];return (w[:,:,None]*_W[i]).sum(1)
def weights(V,T,it=10,ear=None):
    W=raw(V);y,z=V[:,1],V[:,2]
    # голова цельная: всё впереди линии «затылок — горло»
    hd=ss(-.045,.055,z-1.035+(y-1.74)*.10)*ss(1.30,1.42,y);H_=ID[HP+'Head'];W*=(1-hd)[:,None];W[:,H_]+=hd;
    # уши головой не делим
    for s_ in 'LR':
        e=ID[HP+'ear_'+s_];W[:,H_]+=W[:,e];W[:,e]=0
    # сглаживание по сетке
    K=np.round(V*2000).astype(np.int64);_,g=np.unique(K,axis=0,return_inverse=True);g=g.ravel();n=g.max()+1;G=g[T];I=np.r_[G[:,0],G[:,1],G[:,2],G[:,1],G[:,2],G[:,0]];J=np.r_[G[:,1],G[:,2],G[:,0],G[:,0],G[:,1],G[:,2]];X=np.zeros((n,NB));cn=np.bincount(g,minlength=n);np.add.at(X,g,W);X/=cn[:,None];dg=np.maximum(np.bincount(I,minlength=n),1)[:,None]
    for _ in range(it):
        S=np.zeros_like(X);np.add.at(S,I,X[J]);X=X*.5+.5*S/dg
    W=X[g]
    if ear is not None:
        k=ear;s_=np.where(V[k,0]>0,ID[HP+'ear_L'],ID[HP+'ear_R']);up=ss(1.865,1.90,V[k,1]);W[k]=0;W[k,H_]=1-up;W[np.where(k)[0],s_]+=up
    return W
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
CH=[HP+n for n in('Tail','Tail_3','Tail_5','Tail_7','Tail_9')]
def tail_w(V):
    W=np.zeros((len(V),NB));y=V[:,1];Y=[1.349,1.25,1.03,.72,.45]
    for i in range(len(V)):
        q=np.interp(-y[i],[-v for v in Y],range(5));a=int(min(3,q));t=q-a;W[i,ID[CH[a]]]+=1-t;W[i,ID[CH[a+1]]]+=t
    return W
def top4(W):
    o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1);w[w<.02]=0;w/=w.sum(1)[:,None];return o,w
def to_bind(V,W,a=np.radians(9.)):
    """скелет помнит морду на 9° ниже: поворачиваем голову (и всё, что с ней) вокруг её сустава"""
    H_=ID[HP+'Head'];pv=r.pivot[H_];c,s=np.cos(a),np.sin(a);k=W[:,H_]+W[:,ID[HP+'ear_L']]+W[:,ID[HP+'ear_R']];p=V-pv;q=np.c_[p[:,0],p[:,1]*c-p[:,2]*s,p[:,1]*s+p[:,2]*c];return pv+p*(1-k)[:,None]+q*k[:,None]
