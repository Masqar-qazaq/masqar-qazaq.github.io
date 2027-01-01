# слои одежды (платье — камзол — кимешек) не прорезают друг друга: сетку прогоняем по настоящим позам из юрты (poz.json снимает uy/s_lov.js),
# где верхний слой ушёл под нижний — там он берёт вес того, на чём лежит, а остаток отодвигаем наружу
import json,numpy as np
from luch import Tree,vnormals
_P={}
def poses(body,n=48):
    """самые непохожие позы тела: [n,28,3,4]"""
    if not _P:_P.update(json.load(open('/home/claude/adam/poz.json')))
    L=_P.get(body)
    if not L:return None
    A=np.array([x[1:] for x in L],float).reshape(len(L),28,3,4);F=A[:,:,:,:3].reshape(len(L),-1);use=[int(np.argmax(np.linalg.norm(F-F.mean(0),axis=1)))];d=np.linalg.norm(F-F[use[0]],axis=1)
    while len(use)<min(n,len(L)):i=int(np.argmax(d));use.append(i);d=np.minimum(d,np.linalg.norm(F-F[i],axis=1))
    return A[use],[L[i][0] for i in use]
def four(W):o=np.argsort(-W,1)[:,:4];k=np.zeros_like(W);np.put_along_axis(k,o,np.take_along_axis(W,o,1),1);return k/k.sum(1)[:,None]
def posed(X,W,Rl,M):
    w=four(W);A=np.einsum('ij,jkl->ikl',w,Rl);V=np.einsum('ikl,il->ik',np.linalg.inv(A)[:,:3,:],np.c_[X,np.ones(len(X))]);return[np.einsum('ikl,il->ik',np.einsum('ij,jkl->ikl',w,m),np.c_[V,np.ones(len(X))]) for m in M]
def groups(X):K=np.round(X*4000).astype(np.int64);_,g=np.unique(K,axis=0,return_inverse=True);return g.ravel()
def fix(X,T,W,pc,lay,body,Rl,k=1.,eps=.0035,it=7,n=48,log=True):
    """lay: [(верхние куски, нижние куски)], снизу вверх; возвращает вес и место в сшитой позе"""
    import pickle;pickle.dump(dict(X=X,T=T,W=W,pc=pc,lay=lay,body=body,Rl=Rl,k=k),open(f'/tmp/qat_{body}_{len(T)}.pkl','wb'))
    q=poses(body,n)
    if q is None:print('поз нет',body);return X,W
    M,_=q;M=M[:,:W.shape[1]] if W.shape[1]<28 else M;Rl=np.asarray(Rl)[:M.shape[1]];X=X.copy();W=W.copy();g=groups(X);E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]])
    def spread(a):b=a.copy();np.maximum.at(b,E[:,0],a[E[:,1]]*.7);np.maximum.at(b,E[:,1],a[E[:,0]]*.7);m=np.zeros(g.max()+1);np.maximum.at(m,g,b);return m[g]
    def mean(Z):S=np.zeros((g.max()+1,Z.shape[1]));np.add.at(S,g,Z);return(S/np.bincount(g)[:,None])[g]
    w1=W.shape[1]
    for up,lo in lay:
        o=np.isin(pc,up);u=np.isin(pc,lo);To=T[o[T].all(1)];Tu=T[u[T].all(1)]
        if not len(To) or not len(Tu):continue
        cl=Tree(X,To).near(X)[0]<.045*k;Tu=Tu[cl[Tu].all(1)] # только то, что под верхним слоем: предплечье перед грудью — это не «прорезало»
        oi=np.nonzero(o)[0];ui=np.unique(Tu)
        def near(P,q):t=Tree(P,Tu);d,i,a,b=t.near(P[q]);n=t.at(i,a,b,vnormals(P,Tu));n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];return d,((P[q]-t.at(i,a,b,P))*n).sum(1),n,(t,i,a,b)
        d0,s0,n0,_=near(X,oi);lie=d0<.055*k;lim=np.minimum(eps*k,s0)-.001*k # хуже, чем в покое, не становится
        # какие точки нижнего слоя в покое укрыты верхним
        nu=vnormals(X,Tu);to=Tree(X,To);h=(to.ray(X[ui]+nu[ui]*.0002,nu[ui],.05*k)[1]>=0);c=ui[h]
        def check(W,X):
            V=np.zeros(len(X));G=np.zeros((len(X),w1))
            for P in posed(X,W,Rl,M):
                d,s,_,(t,i,a,b)=near(P,oi);v=np.where(lie&(d<.06*k),np.maximum(0,lim-s),0);V[oi]=np.maximum(V[oi],v);q=v>0;G[oi[q]]+=v[q,None]*t.at(i[q],a[q],b[q],W)
                N=vnormals(P,Tu)[c];t2=Tree(P,To);out=t2.ray(P[c]+N*.0002,N,.07*k)[1]>=0;r,j,_,_=t2.ray(P[c]+N*.0002,-N,.030*k);bad=(~out)&(j>=0) # нижние точки, что торчат сквозь верхнюю сетку
                for f in range(3):y=To[j[bad]][:,f];np.maximum.at(V,y,r[bad]+.002*k);np.add.at(G,y,r[bad][:,None]*W[c[bad]])
            return V,G
        V,G=check(W,X);b0=V[oi];best=(V[oi].clip(0,.03).sum(),W.copy())
        for s in range(it):
            g_=G.sum(1);q=g_>1e-6;Wt=W.copy();Wt[q]=G[q]/g_[q,None];a=np.clip(V/(.008*k),0,1);a2=spread(a)*.6;Z=W.copy();Z[q]+=(.6*a[q])[:,None]*(Wt[q]-W[q]);W=mean(Z)
            # сосед тянется следом, чтобы складка была мягкой
            S=np.zeros_like(W);cn=np.zeros(len(W))
            for x,y in((0,1),(1,0)):np.add.at(S,E[:,x],W[E[:,y]]);np.add.at(cn,E[:,x],1)
            m=(o&(cn>0)).astype(float)*np.clip(a2,0,.5);W=mean(W*(1-m[:,None])+S/np.maximum(cn,1)[:,None]*m[:,None]);W/=W.sum(1)[:,None];V,G=check(W,X);e_=V[oi].clip(0,.03).sum()
            if e_<best[0]:best=(e_,W.copy())
        W=best[1];V,G=check(W,X);b1=V[oi].copy()
        bx=(V[oi].clip(0,.03).sum(),X.copy())
        for s in range(4): # остаток — наружу, не больше полутора сантиметров; хуже стало — возвращаемся
            D=np.zeros((len(X),3));D[oi]=n0*np.clip(spread(V)[oi],0,.004*k)[:,None]*lie[:,None];X=X+mean(D);V,G=check(W,X);e_=V[oi].clip(0,.03).sum()
            if e_<bx[0]:bx=(e_,X.copy())
            if V[oi].max()<eps*k:break
        X=bx[1];V,G=check(W,X)
        if log:q=lambda v:f'{int((v>.004*k).sum())} (худшее {1000*v.max():.0f} мм, сумма {1000*v.sum():.0f})';print('   слой',up,'на',lo,'утоплено точек:',q(b0),'→ веса',q(b1),'→ отступ',q(V[oi]),flush=True)
    return X,W
