# ткань для сидящих: тот же крой, но тело садится, пол поднимается — полы ложатся на колени и на кошму сами. python3 otyr_t.py er_s …
from tik import *
from otyr import *
import os
BB=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]]
BT=pickle.load(open('/home/claude/adam/ot_boots.pkl','rb'))
def simsit(V,F,sk,BV,kind,pin,goal,frames=96,move=.55,N=12,bend=8.,tens=25.,shear=12.,mass=.42,quality=8,dist=.006,self_=bool(int(os.environ.get("SELF","0"))),damp=8.,fric=14.,gap=.004):
    s=bpy.context.scene;s.frame_start=1;s.frame_end=frames;t0=time.time();bi,bf=bodymesh(BV);bt=[(v,sd) for (v,f),sd in BT[sk]['lo']];bF=[tuple(f) for f in bf];n=len(bi)
    for (v,f),sd in BT[sk]['lo']:bF+=[tuple(int(i)+n for i in q) for q in f];n+=len(v)
    KT=np.linspace(0,1,N);KV=[];FL=[]
    for t in KT:
        Q,rel,piv,B,M=seat(sk,BV,kind,t,bt);X=np.vstack([Q[bi]]+B);KV.append(X)
        # пол не выше самой низкой точки тела; ноги в сапогах уходят в него чуть-чуть, кошма мягкая
        FL.append(min(Q[bi][:,1].min(),np.vstack(B[:2])[:,1].min())-gap)
    fr=lambda t:1+t*frames*move
    bo=obj_('body',KV[0],bF);bo.shape_key_add(name='0')
    for k in range(1,N):q=bo.shape_key_add(name=str(k));q.data.foreach_set('co',BB(KV[k]).ravel())
    for k in range(1,N):
        q=bo.data.shape_keys.key_blocks[str(k)];q.slider_max=1
        for j,t in enumerate(KT):q.value=1. if j==k else 0.;q.keyframe_insert('value',frame=fr(t))
    bo.modifiers.new('c','COLLISION');bo.collision.thickness_outer=dist;bo.collision.thickness_inner=.02;bo.collision.cloth_friction=fric;bo.collision.damping=.9
    # пол: толстая плита, верхняя грань — кошма
    R=1.6;fv=np.array([[x,y,z] for y in(-.30,0.) for x,z in((-R,-R),(R,-R),(R,R),(-R,R))]);fo=obj_('pol',fv,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],False)
    for t,y in zip(KT,FL):fo.location=(0,0,y);fo.keyframe_insert('location',frame=fr(t))
    fo.modifiers.new('c','COLLISION');fo.collision.thickness_outer=dist;fo.collision.thickness_inner=.10;fo.collision.cloth_friction=fric*.6;fo.collision.damping=.9
    for a in(bo.data.shape_keys.animation_data.action,fo.animation_data.action):
        try:
            for c in a.fcurves:
                for p in c.keyframe_points:p.interpolation='LINEAR'
        except AttributeError:
            for l in a.layers:
                for st in l.strips:
                    for cb in st.channelbags:
                        for c in cb.fcurves:
                            for p in c.keyframe_points:p.interpolation='LINEAR'
    o=obj_('cloth',V,F);o.shape_key_add(name='0');q=o.shape_key_add(name='g');q.data.foreach_set('co',BB(goal).ravel());q.value=0;q.keyframe_insert('value',frame=1);q.value=1;q.keyframe_insert('value',frame=1+frames*.35)
    g=o.vertex_groups.new(name='pin')
    for i in np.nonzero(pin>0)[0]:g.add([int(i)],float(pin[i]),'REPLACE')
    m=o.modifiers.new('cl','CLOTH');S=m.settings;S.quality=quality;S.mass=mass;S.tension_stiffness=S.compression_stiffness=tens;S.shear_stiffness=shear;S.bending_stiffness=bend;S.tension_damping=S.compression_damping=damp;S.shear_damping=damp;S.bending_damping=.6;S.air_damping=1.4;S.vertex_group_mass='pin';S.pin_stiffness=1.
    C=m.collision_settings;C.collision_quality=4;C.distance_min=dist*.6;C.use_self_collision=self_;C.self_distance_min=.005;C.self_friction=6.;m.point_cache.frame_start=1;m.point_cache.frame_end=frames
    for f in range(1,frames+1):
        s.frame_set(f)
        if f%6==0:print(kind,'кадр',f,round(time.time()-t0,1),'с',flush=True)
    v,_=grab(o);drop(o);drop(bo);drop(fo);Q,rel,piv,B,M=seat(sk,BV,kind,1.,bt);return v,dict(floor=FL[-1],rel=rel,piv=piv,M=M,body=Q,kind=kind)

def er_s():
    V=BODY['m']();v,f,pin,g,m=robe(V,hem=.25,ease=(.045,.055,.080),flare=(.13,.13));w,S=simsit(v,f,'m',V,'malda',pin,g,bend=8.,mass=.45,tens=30.);save('er_s',V=w,F=f,m=m,sit=S)
def qart_s():
    V=BODY['m']();v,f,pin,g,m=robe(V,hem=.15,ease=(.060,.065,.085),flare=(.15,.15),sleeve=(.096,.088,.078),over=.05,vneck=(.056,.24,.014),cinch=.022,slit=.014);w,S=simsit(v,f,'m',V,'malda',pin,g,bend=14.,mass=.55,tens=35.);save('qart_s',V=w,F=f,m=m,sit=S)
def bala_s():
    V=BODY['k']();v,f,pin,g,m=robe(V,hem=.20,ease=(.034,.036,.050),flare=(.09,.09),sleeve=(.066,.058,.050),over=.03,vneck=(.040,.11,.008),slit=.008,cinch=.012,vox=.0068,shoulder=.036);w,S=simsit(v,f,'k',V,'malda',pin,g,bend=5.,mass=.40,tens=28.,dist=.005);save('bala_s',V=w,F=f,m=m,sit=S)
KO=dict(hem=.045,ease=(.026,.040,.070),flare=(.17,.20),sleeve=(.066,.064,.060),over=.035,vneck=None,slit=None,cinch=.006,belt=.045,nfold=17,fold=.075,shoulder=.040)
def koilek_s():
    V=BODY['f']();v,f,pin,g,m=robe(V,**{**KO,'hem':.12});w,S=simsit(v,f,'f',V,'tize',pin,g,bend=2.4,mass=.28,tens=22.);save('koilek_s',V=w,F=f,m=m,sit=S)
def koilek_t():
    V=BODY['f']();v,f,pin,g,m=robe(V,**{**KO,'hem':.12});w,S=simsit(v,f,'f',V,'tik',pin,g,bend=2.4,mass=.28,tens=22.);save('koilek_t',V=w,F=f,m=m,sit=S)
def koilek_ks():
    V=BODY['k']();v,f,pin,g,m=robe(V,hem=.14,ease=(.022,.030,.055),flare=(.13,.15),sleeve=(.052,.050,.046),over=.02,vneck=None,slit=None,cinch=.006,belt=.03,vox=.0068,nfold=15,fold=.075,shoulder=.032);w,S=simsit(v,f,'k',V,'tize',pin,g,bend=2.0,mass=.26,tens=20.,dist=.005);save('koilek_ks',V=w,F=f,m=m,sit=S)
if __name__=='__main__':
    for n in sys.argv[1:]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:globals()[n]()
        except Exception as e:
            import traceback;traceback.print_exc()
