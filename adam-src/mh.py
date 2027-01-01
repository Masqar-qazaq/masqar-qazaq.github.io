# человек MakeHuman (CC0): сетка с развёрткой, формы лица и тела, глаза, брови, ресницы — всё в метрах, y вверх, z вперёд
import json,numpy as np
A='/home/claude/ext/vidya-hub_makehuman-core/data/';D='/home/claude/folk/mpfb2/src/mpfb/data/'
def obj(path):
    V=[];T=[];F=[];U=[];G=[];g='body'
    for l in open(path):
        p=l.split()
        if not p:continue
        if p[0]=='v':V.append([float(x) for x in p[1:4]])
        elif p[0]=='vt':T.append([float(x) for x in p[1:3]])
        elif p[0]=='g':g=p[1]
        elif p[0]=='f':
            q=[x.split('/') for x in p[1:]];F.append([int(x[0])-1 for x in q]);U.append([int(x[1])-1 for x in q] if len(q[0])>1 and q[0][1] else [0]*len(q));G.append(g)
    return np.array(V),np.array(T),F,U,np.array(G)
V0,UV0,FACES,FUV,FG=obj(D+'3dobjs/base.obj')
VG=json.load(open(D+'mesh_metadata/basemesh_vertex_groups.json'))
def ids(n):return np.concatenate([np.arange(a,b+1) for a,b in VG[n]])
_T=np.load('/home/claude/adam/targets.npz');_N=set(_T.files)
def target(n):
    k='targets/'+n;d=np.zeros_like(V0);d[_T[k+'.index']]=_T[k+'.vector'].astype(float)*1e-3;return d
MAC=('asian','universal','caucasian','african')
def full(n):
    if '/' in n:return n
    return 'macrodetails/'+n
def shape(parts):
    # parts: имя -> вес; имя без l-/r- применяется к обеим сторонам
    V=V0.copy()
    for n,k in(parts.items() if isinstance(parts,dict) else parts):
        n=full(n)
        if 'targets/'+n+'.index' in _N:V+=target(n)*k
        else:
            a,b=n.rsplit('/',1);L=[f'{a}/{s}-{b}' for s in'lr'] if not a.startswith('expression') else [f'{a}/'+b.replace(q,q+'-'+s,1) for s in('left','right') for q in(b.split('-')[0],)]
            for m in L:
                assert 'targets/'+m+'.index' in _N,(n,m);V+=target(m)*k
    V=V/10.;V[:,1]-=V[ids('joint-ground')].mean(0)[1];return V
W=json.load(open(D+'rigs/standard/weights.game_engine.json'))['weights']
RIG=json.load(open(D+'rigs/standard/rig.game_engine.json'))
def joint(V,n):return V[ids('joint-'+n)].mean(0)
class Proxy:
    # вещь, подогнанная к телу: каждая вершина привязана к треугольнику основы
    def __init__(s,path):
        d=path.rsplit('/',1)[0];s.T=[];sc=[None]*3;on=False;o=None
        for l in open(path):
            p=l.split()
            if not p or p[0][0]=='#':continue
            if p[0]=='obj_file':o=p[1]
            elif p[0] in('x_scale','y_scale','z_scale'):sc['xyz'.index(p[0][0])]=(int(p[1]),int(p[2]),float(p[3]))
            elif p[0]=='verts':on=True
            elif p[0] in('weights','delete_verts','material') :on=False
            elif on:
                if len(p)==1:s.T.append((int(p[0]),0,0,1.,0.,0.,0.,0.,0.))
                elif len(p)==9:s.T.append((int(p[0]),int(p[1]),int(p[2]))+tuple(float(x) for x in p[3:]))
                else:on=False
        s.sc=sc;_,s.uv,s.F,s.FU,_=obj(d+'/'+o)
    def fit(s,V):
        V=V*10.;T=s.T;i=np.array([t[:3] for t in T]);w=np.array([t[3:6] for t in T]);o=np.array([t[6:] for t in T]);P=(V[i]*w[...,None]).sum(1)
        for k in range(3):
            if s.sc[k]:a,b,c=s.sc[k];P[:,k]+=o[:,k]*abs(V[a,k]-V[b,k])/c
            else:P[:,k]+=o[:,k]
        return P/10.
SKIN={k:A+f'skins/{k}/'+f for k,f in dict(old_asian_male='old_lightskinned_male_diffuse2.png',middleage_asian_male='middleage_lightskinned_male_diffuse2.png',young_asian_male='young_lightskinned_male_diffuse3.png',old_asian_female='old_lightskinned_female_diffuse2.png',middleage_asian_female='middleage_lightskinned_female_diffuse2.png',young_asian_female='young_lightskinned_female_diffuse3.png').items()}
