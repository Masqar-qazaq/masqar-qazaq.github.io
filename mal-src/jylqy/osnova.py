# прежнее тело лошади -> гладкая поверхность через те же точки -> поле расстояний (osnova.npz)
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
import numpy as np,scipy.sparse as sp,time
from scipy.ndimage import gaussian_filter,map_coordinates,spline_filter
from luch import Tree,vnormals
def old():
    d=np.load('/home/claude/jylqy/old.npz');P=d['P0']+d['D0'];E=d['E0'];I=d['I0'];m=E[:,2][I[:,0]];body=I[m==0]
    k=np.round(P*2000).astype(int);u,i=np.unique(k,axis=0,return_inverse=True);i=i.ravel();W=np.zeros((len(u),3));np.add.at(W,i,P);W/=np.bincount(i)[:,None];T=i[body];T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])];w=np.zeros((len(u),37));B=d['B0'];Q=d['W0']
    for c in range(4):np.add.at(w,(i,B[:,c]),Q[:,c])
    w/=w.sum(1)[:,None];us=np.unique(T);mp=np.zeros(len(u),int);mp[us]=np.arange(len(us));return W[us],mp[T],w[us]
def loop(V,T):
    """одно дробление Лупа; матрица, чтобы применять и к весам"""
    n=len(V);E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);O=np.r_[T[:,2],T[:,0],T[:,1]];S=np.sort(E,1);u,i=np.unique(S,axis=0,return_inverse=True);i=i.ravel();m=len(u);M=sp.coo_matrix((np.r_[np.full(m,.375),np.full(m,.375),np.full(len(O),.125)],(np.r_[np.arange(m),np.arange(m),i],np.r_[u[:,0],u[:,1],O])),(m,n)).tocsr()
    A=sp.csr_matrix((np.ones(2*m),(np.r_[u[:,0],u[:,1]],np.r_[u[:,1],u[:,0]])),(n,n));d=np.asarray(A.sum(1)).ravel();be=(5/8-(3/8+np.cos(2*np.pi/d)/4)**2)/d;K=sp.diags(be)@A+sp.diags(1-d*be);R=sp.vstack([K,M]).tocsr();f=len(T);a,b,c=i[:f]+n,i[f:2*f]+n,i[2*f:]+n
    T2=np.vstack([np.c_[T[:,0],a,c],np.c_[T[:,1],b,a],np.c_[T[:,2],c,b],np.c_[a,b,c]]);return R,T2
def smooth():
    V,T,w=old();R=sp.identity(len(V)).tocsr();T0=T;n=len(V)
    for _ in range(4):r,T=loop(R@V,T);R=r@R
    C=V.copy()
    for _ in range(6):C+=.55*(V-(R@C)[:n])     # поверхность проходит через прежние точки
    return R@C,T,np.maximum(R@w,0)
LO=np.array([-.02,-.06,-1.02]);HI=np.array([.46,2.10,1.60]);H_=.008
if __name__=='__main__':
    t=time.time();V,T,w=smooth();print('точек',len(V),'граней',len(T),'края',V.min(0).round(3),V.max(0).round(3));N=vnormals(V,T);tr=Tree(V,T);n=np.ceil((HI-LO)/H_).astype(int)+1;g=[LO[k]+H_*np.arange(n[k]) for k in range(3)];P=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3);d,i,a,b=tr.near(P);q=tr.at(i,a,b);nn=tr.at(i,a,b,N);s=np.sign(((P-q)*nn).sum(1));s=np.where(s==0,1,s).reshape(n);d=d.reshape(n);from scipy.ndimage import label;free=d>H_*.9;l,_=label(free);out=l==l[-1,-1,-1];s=np.where(free,np.where(out,1,-1),s);D=d*s;print('поле',D.shape,round(time.time()-t,1));np.savez('osnova.npz',V=V,T=T,w=w,D=D.astype(np.float32))
