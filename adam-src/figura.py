# сборка фигуры: подробная ткань и вещи -> две лёгкие сетки с одной картинкой (рельеф, затенение, отделка с узором)
import sys;sys.path.insert(0,'/home/claude/adam')
from buiym import *
W27={k:SK_['B'][k]['W'] for k in SK_['B']}
def noise3(P,f,seed=0):
    q=P*f+seed*17.3+100;i=np.floor(q).astype(np.int64);t=q-i;t=t*t*(3-2*t);o=0
    def hsh(a,b,c):x=(a*73856093)^(b*19349663)^(c*83492791)^(seed*2654435);x=(x^(x>>13))*1274126177;return((x^(x>>16))&0xffff)/65535.
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):o=o+hsh(i[:,0]+a,i[:,1]+b,i[:,2]+c)*np.abs(1-a-t[:,0])*np.abs(1-b-t[:,1])*np.abs(1-c-t[:,2])
    return o
def bodyw(sk,P,only=None,k=6):
    """веса костей у точек одежды — с ближайших точек тела, сглаженно"""
    from scipy.spatial import cKDTree
    B=SK_['B'][sk];i=SK_['body'];W=W27[sk][i];V=B['V'][i]
    if only is not None:m=only(V,W);V=V[m];W=W[m]
    d,j=cKDTree(V).query(P,k=k*3);w=1/(d+.006)**2;return(W[j]*w[...,None]).sum(1)/w.sum(1)[:,None]
def smoothw(V,T,W,it,mask=None):
    n=len(V);E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=np.vstack([E,E[:,::-1]]);import scipy.sparse as sp;A=sp.csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n));A.data[:]=1;d=np.asarray(A.sum(1)).ravel();L=sp.diags(1/np.maximum(d,1))@A
    # совпавшие точки (швы развёртки) должны получить одно и то же
    K=np.round(V*4000).astype(np.int64);_,g=np.unique(K,axis=0,return_inverse=True);g=g.ravel()
    for _ in range(it):
        N=.5*W+.5*(L@W);W=N if mask is None else W*(1-mask[:,None])+N*mask[:,None];S=np.zeros((g.max()+1,W.shape[1]));c=np.bincount(g);
        for k in range(W.shape[1]):S[:,k]=np.bincount(g,W[:,k])
        W=(S/c[:,None])[g]
    return W/np.maximum(W.sum(1),1e-9)[:,None]
NC=10 # столбцов подола, по две кости в каждом
def skirtw(sk,P,W,top,mid,hem,cz,rigid=.0):
    """низ халата висит на десяти цепочках: вес делится между двумя соседними столбцами и двумя звеньями; сверху — таз"""
    n=len(P);O=np.zeros((n,len(NM)+2*NC));O[:,:len(NM)]=W;y=P[:,1];a=np.arctan2(P[:,0],P[:,2]-cz)/(2*np.pi)*NC;i=np.floor(a).astype(int);f=a-i;f=f*f*(3-2*f);k=ss(top+.03,top-.10,y);s=ss(mid+.12,mid-.12,y)
    O[:,:len(NM)]*=(1-k)[:,None]
    for q,w in((i%NC,1-f),((i+1)%NC,f)):
        O[np.arange(n),len(NM)+q*2]+=k*w*(1-s);O[np.arange(n),len(NM)+q*2+1]+=k*w*s
    return O
def trims(A,P,G,width=.036,cord=.0016,step=.0030,quilt=0.,ornk=1.,scale=.088):
    """кромка с узором, шнур по краю, запах левой полы, швы; возвращает (высота, m, затенение)"""
    e=A['edge'];al=A['along'];st=A['step'];n=len(P);t=1-ss(width-.0012,width+.0012,e);o=orn(al/scale,1-np.clip((e-.0045)/(width-.0085),0,1))*(e>.0045)*(e<width-.004)*ornk;h=t*.0009+o*.0007
    h+=cord*np.exp(-((e-.0016)/.0016)**2)+.0010*np.exp(-((e-width)/.0013)**2)*(width>0);m=np.clip(t*.5+o*.5*t,0,1)
    on=np.abs(st)<.05;h+=np.where(on,step*ss(-.0012,.0012,st)*np.exp(-np.maximum(st,0)/.05),0);dark=np.where(on&(st<0),1-.55*np.exp(st/.006),1.)
    if quilt:h+=quilt*(np.abs(np.sin(np.pi*A['arc']/.030))**.55)*(1-t)*(1-A['arm'])+quilt*.0*A['arm']
    h+=(noise3(P,60,2)-.5)*.0008+(noise3(P,160,5)-.5)*.0004;return h,m,dark
def under(V,tree,margin=.006,reach=.05,hN=None):
    # всё, что под полотном, задвигаем под него
    n=vnormals(tree.V,tree.T) if hN is None else hN;V=V.copy()
    for _ in range(2):
        d,i,u,v=tree.near(V);q=tree.at(i,u,v);g=tree.at(i,u,v,n);g/=np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None];s=((V-q)*g).sum(1);k=(d<reach)&(s>-margin);V[k]-=g[k]*(s[k]+margin)[:,None]
    return V
