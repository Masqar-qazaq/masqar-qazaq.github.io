# камзол и другие вещи поверх сшитого: берём кусок полотна, режем ровно по полю, разглаживаем и отодвигаем наружу
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from buiym import *
from scipy.spatial import cKDTree
import scipy.sparse as sp
def clip_(V,T,d,A=None):
    """ровный срез по полю d (остаётся d<=0); A — величины по точкам, их делим вместе с рёбрами"""
    V=np.asarray(V,float);A=A or {};n=len(V);key={};par=[];Q=[];neg=d<=0;ins=neg[T];allin=ins.all(1);Q=[tuple(t) for t in T[allin]];mix=ins.any(1)&~allin
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in key:key[k]=n+len(par);t=d[a]/(d[a]-d[b]);par.append((a,b,t))
        return key[k]
    for t in T[mix]:
        p=[]
        for i in range(3):
            a,b=int(t[i]),int(t[(i+1)%3])
            if neg[a]:p.append(a)
            if neg[a]!=neg[b]:p.append(cut(a,b))
        for i in range(1,len(p)-1):Q.append((p[0],p[i],p[i+1]))
    Q=np.array(Q).reshape(-1,3).astype(int);p=np.array(par).reshape(-1,3);a=p[:,0].astype(int);b=p[:,1].astype(int);t=p[:,2]
    ext=lambda X:np.concatenate([X,X[a]*(1-t).reshape((-1,)+(1,)*(X.ndim-1))+X[b]*t.reshape((-1,)+(1,)*(X.ndim-1))]) if len(p) else X
    V2=ext(V);A2={k:ext(np.asarray(x,float)) for k,x in A.items()};u,i=np.unique(Q,return_inverse=True);return V2[u],i.reshape(-1,3),{k:x[u] for k,x in A2.items()}
def border(T):
    from collections import defaultdict
    E={}
    for t in T:
        for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):k=(min(a,b),max(a,b));E[k]=None if k in E else (int(a),int(b))
    N={a:b for v in E.values() if v for a,b in[v]};loops=[];seen=set()
    for s in list(N):
        if s in seen:continue
        L=[s];seen.add(s);q=N[s]
        while q in N and q not in seen:L.append(q);seen.add(q);q=N[q]
        loops.append(L)
    return loops
def lap_(V,T,it,fix=None,k=.5):
    n=len(V);E=np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]);E=np.vstack([E,E[:,::-1]]);A=sp.csr_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n));A.data[:]=1;L=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A;V=V.copy()
    for _ in range(it):
        N=V*(1-k)+(L@V)*k;V=N if fix is None else np.where(fix[:,None],V,N)
    return V
def smooth_loop(V,L,it):
    # край без зубцов: каждая точка — к соседям по краю
    i=np.array(L);P=V[i]
    for _ in range(it):P=P*.5+(np.roll(P,1,0)+np.roll(P,-1,0))*.25
    V[i]=P
def edgeat(V,T,min_=30):
    """сколько до края и сколько пройдено вдоль него — для каймы с узором"""
    L=[l for l in border(T) if len(l)>=min_];P=np.vstack([V[l] for l in L]);s=np.concatenate([np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[l],axis=0),axis=1))]+1.7*i for i,l in enumerate(L)]);d,j=cKDTree(P).query(V);return d,s[j]
def armplanes(sk):
    # плоскости проймы: в исходной позе, где рука отведена, поперёк плеча
    B=SK_['B'][sk];M=B['M'];o=[]
    for s in'lr':
        inv=lambda n:(np.linalg.inv(M[n])@np.r_[B['piv'][ID[n]],1])[:3];a,b=inv('uarm_'+s),inv('larm_'+s);u=(b-a)/np.linalg.norm(b-a);o.append((a,u))
    return o
def vest(d,sk,k,hem,off=.010,vn=(.054,.20),open_=.05,arm=-.006,armr=.118,smooth=26,necky=-.012,wave=0.,cut=False):
    """d — сшитое полотно (tk_*), возвращает подробную сетку жилета и разметку"""
    V=d['V'];T=tris([tuple(f) for f in d['F']]);m=d['m'];ny=np.ravel(m['ny']);ny,nz=(ny[1],ny[2]) if len(ny)==3 else (float(ny[0]),0.);wy=m['wy'];X0=np.asarray(d['V0']);A=dict(x0=X0,V=V,arc=m['at']['arc'],arm=m['at']['arm'])
    P=V;Q=T
    def go(f):
        nonlocal P,Q,A
        P,Q,A=clip_(P,Q,f(P,A),A)
    for (c,u),g in zip(armplanes(sk),(1,-1)):go(lambda p,a:np.where(a['x0'][:,0]*g>0,np.minimum((a['x0']-c)@u-arm*k,armr*k-np.linalg.norm(np.cross(a['x0']-c,u),axis=1)),-1.))
    Y_=lambda p,a:a['x0'] if cut else p # сидящему режем по выкройке, а не по тому, как полотно легло
    go(lambda p,a:Y_(p,a)[:,1]-(ny+necky*k));go(lambda p,a:hem-Y_(p,a)[:,1])
    w,dp=vn or(0,.2);yb=ny-dp*k
    def front(p,a):
        # вырез клином до груди, ниже сходится, от талии вниз полы расходятся
        p=Y_(p,a);t=np.clip((p[:,1]-yb)/(dp*k),0,1.4);h=np.where(p[:,1]>yb,w*k*t**.85,0);lo=np.clip((wy-.035*k-p[:,1])/max(1e-3,wy-hem),0,1);h=h+open_*k*lo**.8;return np.where(p[:,2]>nz-.01*k,h+.0022*k-np.abs(p[:,0]),-1.)
    if vn:go(front)
    # самый большой связный кусок
    n=len(P);G=sp.csr_matrix((np.ones(len(Q)*2),(np.r_[Q[:,0],Q[:,1]],np.r_[Q[:,1],Q[:,2]])),(n,n));from scipy.sparse.csgraph import connected_components as cc;_,lb=cc(G,directed=False);big=np.argmax(np.bincount(lb));Q=Q[(lb[Q]==big).all(1)];u,i=np.unique(Q,return_inverse=True);Q=i.reshape(-1,3);P=P[u];A={q:x[u] for q,x in A.items()}
    loops=border(Q);fix=np.zeros(len(P),bool)
    for l in loops:
        smooth_loop(P,l,30);fix[l]=1
    lo=ss(wy-.02*k,wy-.12*k,(A['x0'] if cut else P)[:,1]);S1=lap_(P,Q,smooth*3,fix);S2=lap_(P,Q,smooth,fix);P=S1*(1-lo)[:,None]+S2*lo[:,None];N=vnormals(P,Q);N=lap_(N,Q,8);N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
    # талия прилегает
    P=P+N*(off*k*(1-.35*np.exp(-(((A['x0'] if cut else P)[:,1]-wy)/(.035*k))**2)))[:,None]
    for l in border(Q):smooth_loop(P,l,8)
    e,s=edgeat(P,Q);return dict(V=P,T=Q,at=dict(edge=e,along=s,step=np.full(len(P),9.),arc=A['arc'],arm=np.zeros(len(P))),x0=A['x0'])
if __name__=='__main__':
    from vid import view,sheet
    I=[]
    for n,sk,kw in(('koilek','f',{}),('koilek_k','k',dict(vn=(.050,.15),open_=.05))):
        d=pickle.load(open(f'tk_{n}.pkl','rb'));B=SK_['B'][sk];k=B['piv'][ID['calf_l']][1]/.49;wy=d['m']['wy'];r=vest(d,sk,k,wy-.27*k,**kw);print(n,'k',round(k,3),{q:B['piv'][ID[q]].round(3).tolist() for q in('spine1','spine2','neck','head','uarm_l','larm_l')},'камзол',len(r['V']),len(r['T']),[len(l) for l in border(r['T'])])
        pickle.dump(r,open(f'kz_{n}.pkl','wb'));t=Tree(r['V'],r['T']);from figura import under;D=under(d['V'],t,.004*k,.045*k,vnormals(r['V'],r['T']));T=tris([tuple(f) for f in d['F']]);b=B['V'];tb=tris([tuple(f) for f in SK_['F']]);A=np.vstack([r['V'],D,b]);TT=np.vstack([r['T'],T+len(r['V']),T[:,::-1]+len(r['V']),tb+len(r['V'])+len(D)]);N=np.vstack([vnormals(r['V'],r['T']),vnormals(D,T),vnormals(b,tb)]);C=np.vstack([np.tile([.12,.16,.35],(len(r['V']),1)),np.tile([.55,.20,.20],(len(D),1)),np.tile([.62,.45,.36],(len(b),1))]);h=b[:,1].max()
        C[:len(r['V'])][r['at']['edge']<.022*k]=[.62,.48,.20]
        for a in(15,75,195):
            q=np.radians(a);I.append(view(A,TT,(np.sin(q)*1.9*h,h*.85,np.cos(q)*1.9*h),(0,h*.62,0),24,420,640,col=C,N=N))
    cv2.imwrite('pre/kamzol.jpg',sheet(I,6),[1,88])
