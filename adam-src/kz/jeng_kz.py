# рукава для вида глазами всадника: труба ткани вокруг руки падает по-настоящему, пока рука поднимается к поводьям, — складки у локтя и на предплечье получаются сами
import numpy as np,numba,sys;sys.path[:0]=['/home/claude/adam/kz','/home/claude/adam','/home/claude/folk/bpy']
import json,pickle
from scipy.spatial.transform import Rotation as Ro,Slerp
from kiim import *
from kozgal import NM,PA,ID
import bpy
S_=pickle.load(open('/home/claude/adam/suyek.pkl','rb'));B_=S_['B']['m'];piv=np.array(B_['piv']);POZA=sys.argv[1] if len(sys.argv)>1 else '/home/claude/adam/kz/poza.json'
M1=np.array(json.load(open(POZA))['stoit']['M']).reshape(27,3,4);NB=27;PAR_=[NM.index(p) if p in NM else -1 for p in [PA[n] for n in NM]] if isinstance(PA,dict) else list(PA)
def rotof(A):
    u,_,v=np.linalg.svd(A);r=u@v;return r if np.linalg.det(r)>0 else -r
R1=np.array([rotof(M1[i,:,:3]) for i in range(NB)]);O1=np.array([M1[i]@np.r_[piv[i],1] for i in range(NB)])
def pose(t):
    if t>=1:return M1
    M=np.zeros((NB,3,4));R=[None]*NB;O=[None]*NB
    for i in range(NB):
        p=PAR_[i];Rl=R1[i] if p<0 else R1[p].T@R1[i];q=Slerp([0,1],Ro.from_matrix(np.stack([np.eye(3),Rl])))(t).as_matrix();R[i]=q if p<0 else R[p]@q;O[i]=piv[i]*(1-t)+O1[i]*t if p<0 else O[p]+R[p]@(piv[i]-piv[p]);M[i,:,:3]=R[i];M[i,:,3]=O[i]-R[i]@piv[i]
    return M
def skin(V,W,M):return np.einsum('ij,jkl,il->ik',W,M,np.c_[V,np.ones(len(V))])
def simul(V,F,body,pin,goals,frames=120,bend=12.,mass=.40,tens=30.,shear=10.,dist=.0055,fric=14.,move=.55):
    s=bpy.context.scene;s.frame_start=1;s.frame_end=frames;n=len(body)
    def keys(o,L):
        o.shape_key_add(name='0')
        for k,(t,v) in enumerate(L[1:],1):q=o.shape_key_add(name=str(k));q.data.foreach_set('co',B(v).ravel())
        for k in range(1,len(L)):
            q=o.data.shape_keys.key_blocks[str(k)];q.slider_max=1
            for j,(t,_) in enumerate(L):q.value=1. if j==k else 0.;q.keyframe_insert('value',frame=1+t*frames*move)
        for c in o.data.shape_keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for p in c.keyframe_points:p.interpolation='LINEAR'
    bo=obj_('body',body[0][1],body[0][2]);keys(bo,[(t,v) for t,v,_ in body]);bo.modifiers.new('c','COLLISION');bo.collision.thickness_outer=dist;bo.collision.thickness_inner=.02;bo.collision.cloth_friction=fric;bo.collision.damping=.9
    o=obj_('cloth',V,F);keys(o,goals);g=o.vertex_groups.new(name='pin')
    for i in np.nonzero(pin>0)[0]:g.add([int(i)],float(pin[i]),'REPLACE')
    m=o.modifiers.new('cl','CLOTH');S=m.settings;S.quality=12;S.mass=mass;S.tension_stiffness=S.compression_stiffness=tens;S.shear_stiffness=shear;S.bending_stiffness=bend;S.tension_damping=S.compression_damping=10.;S.shear_damping=8.;S.bending_damping=.8;S.air_damping=1.4;S.vertex_group_mass='pin';S.pin_stiffness=1.
    C=m.collision_settings;C.collision_quality=5;C.distance_min=dist*.6;C.use_self_collision=True;C.self_distance_min=.005;C.self_friction=6.;m.point_cache.frame_start=1;m.point_cache.frame_end=frames
    for f in range(1,frames+1):
        s.frame_set(f)
        if f%40==0:print('ткань, кадр',f,flush=True)
    v,_=grab(o);drop(o);drop(bo);return v
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    V=np.array(B_['V']);W=np.array(B_['W']);W=W/np.maximum(W.sum(1,keepdims=True),1e-9);F=[tuple(f) for f in S_['F']];u=sorted({i for f in F for i in f});r={i:k for k,i in enumerate(u)};F=[tuple(r[i] for i in f) for f in F]
    BV=V[u];BW=W[u];N=10;steps_=[(k/N,skin(BV,BW,pose(k/N)),F) for k in range(N+1)]
    a,b,c=[piv[ID[n]] for n in('uarm_l','larm_l','hand_l')];d2=(c-b)/np.linalg.norm(c-b);NA,NL=44,66
    # ось рукава: плечо — локоть — запястье; у локтя дуга
    key=[a+(b-a)*.20,a+(b-a)*.5,a+(b-a)*.85,b+(c-b)*.06,b+(c-b)*.35,b+(c-b)*.7,c,c+d2*.022];rad=[.0755,.0735,.0705,.0680,.0610,.0540,.0485,.0475]
    from scipy.interpolate import CubicSpline
    s=np.r_[0,np.cumsum([np.linalg.norm(key[i+1]-key[i]) for i in range(len(key)-1)])];cs=CubicSpline(s,np.array(key));rs=np.interp;sl=np.linspace(0,s[-1],NL);P=cs(sl);Rr=np.interp(sl,s,rad);D=cs(sl,1);D/=np.linalg.norm(D,axis=1)[:,None]
    X=np.cross(D,[0,0,1.]);X/=np.linalg.norm(X,axis=1)[:,None];Y=np.cross(X,D);A=np.linspace(0,2*np.pi,NA,endpoint=False);T=np.array([[P[j]+(X[j]*np.cos(t)+Y[j]*np.sin(t))*Rr[j] for t in A] for j in range(NL)]);TV=T.reshape(-1,3);TF=[(j*NA+i,(j+1)*NA+i,(j+1)*NA+(i+1)%NA,j*NA+(i+1)%NA) for j in range(NL-1) for i in range(NA)]
    # чтобы складки легли живо, а не ровными кольцами, ткань чуть неровная
    rng=np.random.default_rng(7);TV=TV+np.repeat(X,NA,0)*rng.normal(0,.0012,(len(TV),1))
    # верх рукава пришит к плечу: держится там, где его несёт плечо
    fg=pickle.load(open('/home/claude/adam/fg_er.pkl','rb'))['lod'][0];from scipy.spatial import cKDTree
    W0=fg['W'][:,:27];W0=W0/W0.sum(1,keepdims=True);dd,ii=cKDTree(fg['V']).query(TV,k=6);ww=1/(dd+.006)**2;ww/=ww.sum(1,keepdims=True);TW=(W0[ii]*ww[...,None]).sum(1)
    # верх пришит к плечу, край держится у запястья (в настоящем рукаве его держит сама рука): опоры едут вместе с рукой
    LW=np.zeros((NA*3,27));LW[:,ID['larm_l']]=1;AL=np.zeros((NA*3,27));pin=np.zeros(len(TV));pin[:NA*2]=1;pin[NA*2:NA*3]=.6;pin[-NA:]=.85;pin[-2*NA:-NA]=.5
    def goal_(t):
        m=pose(t);g=TV.copy();g[:NA*3]=skin(TV[:NA*3],TW[:NA*3],m);g[-NA*3:]=skin(TV[-NA*3:],LW,m);return g
    Q=simul(TV,TF,steps_,pin,[(k/N,goal_(k/N)) for k in range(N+1)],frames=130)
    pickle.dump(dict(V=Q,F=TF,NA=NA,NL=NL,V0=TV,W=TW,sl=sl/sl[-1]),open('/home/claude/adam/kz/jeng_l.pkl','wb'));print('рукав',Q.min(0).round(3),Q.max(0).round(3))
