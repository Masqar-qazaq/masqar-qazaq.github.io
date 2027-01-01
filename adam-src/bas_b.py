# лёгкая голова: половина, упрощённая с упором на глаза, нос и рот; одна сетка на всех, у каждой головы свои точки и своя кожа
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from pisir import *;import pickle
D_=pickle.load(open('/home/claude/adam/bas_a.pkl','rb'));HH=D_['H'];FQ=D_['F'];LU=D_['uv'].reshape(-1,4,2)
def split():
    # половина x>=0, разрезанная по швам развёртки
    V=HH['er']['V'];key={};T=[]
    for f,u in zip(FQ,LU):
        if V[list(f)][:,0].mean()<=0 or u[:,0].mean()<.30:continue # глазница изнутри не нужна
        q=[key.setdefault((a,int(round(b[0]*1e5)),int(round(b[1]*1e5))),len(key)) for a,b in zip(f,u)];T+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    K=list(key);return np.array([k[0] for k in K]),np.array([[k[1]/1e5,k[2]/1e5] for k in K]),np.array(T)
SV,SU,ST=split()
ISN=SU[:,0]<.63 # точки шеи: лист тела, а не головы
# внутренность рта: точки за губами, у которых нормаль смотрит внутрь; берём отдельный лист развёртки
def _inner():
    par=list(range(len(SV)))
    def f(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for a,b,c in ST:par[f(a)]=f(b);par[f(c)]=f(b)
    r=np.array([f(i) for i in range(len(SV))]);V=HH['er']['V'][SV];e=HH['er']['eye']['l']['c'];out=[];keep=[]
    for q in np.unique(r):
        k=r==q;c=V[k].mean(0);print('  лист',int(k.sum()),'точек, середина',c.round(3),'развёртка',SU[k].mean(0).round(3))
        if e[1]-.09<c[1]<e[1]-.035 and .02<c[2]<e[2]:out+=list(np.nonzero(k)[0])
        keep.append((q,k,c))
    return np.array(out,int),r
MOUTH,SHEET=_inner()
def lens(P,c,R,m):
    d=np.linalg.norm(P-c,axis=1)/R;k=np.where(d<1,1+(m-1)*(1-np.minimum(d,1)**2)**2,1);return c+(P-c)*k[:,None]
def warp(P):
    e=HH['er']['eye']['l'];c=e['c'];H=HH['er'];mo=np.array([0,c[1]-.062,c[2]+.018]);no=np.array([0,c[1]-.030,c[2]+.030])
    # череп под шапкой и шея — грубее
    y=P[:,1];k=np.clip((y-(c[1]+.05))/.03,0,1)+np.clip((c[1]-.115-y)/.03,0,1)+np.clip((c[2]-.115-P[:,2])/.03,0,1);k=np.clip(k,0,1);ctr=np.array([0,c[1],c[2]-.09]);Q=ctr+(P-ctr)*(1-.0*k)[:,None]
    # полость рта внутри — почти без граней
    inn=np.zeros(len(P),bool);inn[MOUTH]=1;Q[inn]=mo+(Q[inn]-mo)*.12
    Q=lens(Q,c+np.array([0,0,.012]),.036,2.3);Q=lens(Q,mo,.040,1.9);Q=lens(Q,no,.034,1.8);return Q
def low(n):
    P=warp(HH['er']['V'][SV]);y=HH['er']['V'][SV];m=pyfqmr.Simplify();m.setMesh(P*100,ST.astype(np.int32));m.simplify_mesh(target_count=n,aggressiveness=4,preserve_border=True,verbose=False);v,f,_=m.getMesh();v=np.array(v)/100;f=np.array(f).astype(int);t=Tree(P,ST);d,i,a,b=t.near(v);L_=SHEET[ST[i][:,0]];print('голова',len(v),'точек',len(f),'граней; промах, мм',round(d.max()*1000,2))
    return f,i,a,b
def put(X,L):
    f,i,a,b=L;t=ST[i];return X[t[:,0]]*(1-a-b)[:,None]+X[t[:,1]]*a[:,None]+X[t[:,2]]*b[:,None]
if __name__=='__main__':
    from vid import view,sheet
    I=[]
    for n in(1500,460):
        L=low(n)
        for h in('er','ata','ana','ul'):
            v=put(HH[h]['V'][SV],L);N=put(HH[h]['N'][SV],L);N/=np.linalg.norm(N,axis=1)[:,None];V2=np.vstack([v,v*[-1,1,1]]);N2=np.vstack([N,N*[-1,1,1]]);T2=np.vstack([L[0],L[0][:,::-1]+len(v)]);c=HH[h]['eye']['l']['c'];t=(0,c[1]-.02,c[2]-.06);I.append(view(V2,T2,(.35,c[1]+.03,c[2]+.85),t,17,420,460,N=N2))
    cv2.imwrite('/home/claude/adam/bas.jpg',sheet(I,4),[1,90])
