# тело человека: основа MakeHuman (CC0), восточные черты лица, поза стоя с опущенными руками
import json,gzip,re,numpy as np
D='/home/claude/folk/mpfb2/src/mpfb/data/'
def load():
    V=[];F=[];G=[];g=None
    for l in open(D+'3dobjs/base.obj'):
        if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '):g=l.split()[1]
        elif l.startswith('f '):F.append([int(p.split('/')[0])-1 for p in l.split()[1:]]);G.append(g)
    return np.array(V),F,G
V0,FACES,FG=load()
VG=json.load(open(D+'mesh_metadata/basemesh_vertex_groups.json'))
def ids(name): return np.concatenate([np.arange(a,b+1) for a,b in VG[name]])
W=json.load(open(D+'rigs/standard/weights.game_engine.json'))['weights']
# кости сводим к нашим суставам
J=['torso','head','uarm_l','larm_l','uarm_r','larm_r','thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r']
def joint_of(b):
    s='_l' if b.endswith('_l') else '_r' if b.endswith('_r') else ''
    if b.startswith(('Root','pelvis','spine','clavicle')):return 'torso'
    if b.startswith(('neck','head')):return 'head'
    if b.startswith('upperarm'):return 'uarm'+s
    if b.startswith('thigh'):return 'thigh'+s
    if b.startswith('calf'):return 'calf'+s
    if b.startswith(('foot','ball')):return 'foot'+s
    return 'larm'+s
WM=np.zeros((len(V0),len(J)))
for b,l in W.items():
    j=J.index(joint_of(b))
    for i,x in l: WM[i,j]+=x
WM/=np.maximum(WM.sum(1,keepdims=True),1e-9)
def target(name,k=1.0):
    d=np.zeros_like(V0)
    with gzip.open(D+'targets/macrodetails/'+name+'.target.gz','rt') as f:
        for l in f:
            if l[0]=='#' or not l.strip():continue
            p=l.split();d[int(p[0])]+=[float(x) for x in p[1:4]]
    return d*k
def body(parts):
    V=V0.copy()
    for n,k in parts:V=V+target(n,k)
    V=V/10.0  # дециметры в метры
    V[:,1]-=V[ids('joint-ground')].mean(0)[1]
    return V
def joints(V):
    c=lambda n:V[ids('joint-'+n)].mean(0)
    return dict(hip_l=c('l-upper-leg'),hip_r=c('r-upper-leg'),knee_l=c('l-knee'),knee_r=c('r-knee'),ankle_l=c('l-ankle'),ankle_r=c('r-ankle'),sh_l=c('l-shoulder'),sh_r=c('r-shoulder'),el_l=c('l-elbow'),el_r=c('r-elbow'),ha_l=c('l-hand'),ha_r=c('r-hand'),neck=c('neck'),head=c('head'),pelvis=c('pelvis'),sp=c('spine-3'))
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);c,s=np.cos(a),np.sin(a);x,y,z=ax;C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def between(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);s=np.linalg.norm(v);c=a@b
    return np.eye(3) if s<1e-8 else rot(v,np.arctan2(s,c))
def lbs(V,Jt,R):
    # R: сустав -> (поворот, точка опоры, сустав-родитель)
    M={}
    def mat(j):
        if j in M:return M[j]
        r,p,par=R.get(j,(np.eye(3),np.zeros(3),None));m=np.eye(4);m[:3,:3]=r;m[:3,3]=p-r@p
        if par:m=mat(par)@m
        M[j]=m;return m
    out=np.zeros_like(V);H=np.c_[V,np.ones(len(V))]
    for k,j in enumerate(J):
        w=WM[:,k]
        if w.max()<=0:continue
        out+=w[:,None]*(H@mat(j).T)[:,:3]
    return out
def stand(V,spread=.13,elbow=.28):
    # руки из положения в стороны опускаем вдоль тела, локти чуть согнуты
    q=joints(V);R={}
    for s,sg in(('l',1),('r',-1)):
        up=q['el_'+s]-q['sh_'+s];want=np.array([sg*np.sin(spread),-np.cos(spread),.02]);Ru=between(up,want)
        fo=q['ha_'+s]-q['el_'+s];fo1=Ru@fo;wf=np.array([sg*(np.sin(spread)-.03),-np.cos(elbow),np.sin(elbow)]);Rf=between(fo1,wf)
        # кисть разворачиваем ладонью к бедру
        R['uarm_'+s]=(Ru,q['sh_'+s],None);e=q['el_'+s];R['larm_'+s]=(Ru.T@Rf@Ru,e,'uarm_'+s)
    return lbs(V,q,R)
