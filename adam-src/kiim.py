# одежда: кроим облегающую заготовку вокруг тела и даём ей упасть по-настоящему (ткань в Blender) — складки получаются сами
import sys;sys.path.insert(0,'/home/claude/folk/bpy')
import bpy,bmesh,numpy as np,math,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from tulga import *
B=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]]      # наши оси -> Blender
I=lambda v:np.c_[v[:,0],v[:,2],-v[:,1]]      # и обратно
def obj_(name,V,F,smooth=True):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(p) for p in B(np.asarray(V,float))],[],[tuple(int(i) for i in f) for f in F]);m.update();m.polygons.foreach_set('use_smooth',[smooth]*len(m.polygons));o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);return o
def grab(o):
    d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=e.to_mesh();v=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',v);F=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear();return I(v.reshape(-1,3)),F
def drop(o):bpy.data.objects.remove(o,do_unlink=True)
def rings(L,n=64):
    # L: (y, rx, rz, cx, cz[, cy наклон]) снизу вверх, закрыто крышками
    V=[];F=[]
    for y,rx,rz,cx,cz in L:
        for i in range(n):t=2*np.pi*i/n;V.append((cx+np.sin(t)*rx,y,cz+np.cos(t)*rz))
    for j in range(len(L)-1):
        for i in range(n):a=j*n+i;b=j*n+(i+1)%n;F.append((a,b,b+n,a+n))
    F.append(tuple(range(n))[::-1]);F.append(tuple((len(L)-1)*n+i for i in range(n)));return np.array(V),F
def tube(P,R,n=36):
    # труба по точкам P с радиусами R (число или пара)
    P=[np.array(p,float) for p in P];V=[];F=[];u0=None
    for k,p in enumerate(P):
        d=P[min(len(P)-1,k+1)]-P[max(0,k-1)];d/=np.linalg.norm(d);u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(u,d);r=R[k] if hasattr(R[k],'__len__') else(R[k],R[k])
        for i in range(n):t=2*np.pi*i/n;V.append(p+u*np.cos(t)*r[0]+w*np.sin(t)*r[1])
    for j in range(len(P)-1):
        for i in range(n):a=j*n+i;b=j*n+(i+1)%n;F.append((a,a+n,b+n,b))
    F.append(tuple(range(n)));F.append(tuple((len(P)-1)*n+i for i in range(n))[::-1]);return np.array(V),F
def union(parts,vox,smooth=6):
    V=[];F=[];n=0
    for v,f in parts:V.append(v);F+=[tuple(i+n for i in q) for q in f];n+=len(v)
    o=obj_('u',np.concatenate(V),F);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free();r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=vox;s=o.modifiers.new('s','SMOOTH');s.iterations=smooth;s.factor=.5;v,f=grab(o);drop(o);return v,f
def section(V,y,test=None,dy=.012,n=72):
    # очертание тела на высоте y: радиус по углам вокруг середины
    p=V[abs(V[:,1]-y)<dy];p=p[test(p)] if test is not None else p;c=np.array([(p[:,0].max()+p[:,0].min())/2,(p[:,2].max()+p[:,2].min())/2]);a=np.arctan2(p[:,0]-c[0],p[:,2]-c[1]);r=np.hypot(p[:,0]-c[0],p[:,2]-c[1]);A=np.linspace(-np.pi,np.pi,n,endpoint=False);R=np.array([r[np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.12].max(initial=0) for t in A])
    for i in range(n):
        if R[i]==0:R[i]=max(R[i-1],R[(i+1)%n])
    return c,A,R
def simulate(V,F,body,pin=None,goal=None,frames=80,bend=3.,tens=25.,shear=12.,mass=.32,quality=8,dist=.007,self_=False,damp=8.,shrink=0.,log=True,press=0.,fric=12.,settle=None):
    # body: список (доля времени 0…1, вершины, грани) — тело переходит из первой позы в последнюю за первую половину кадров
    s=bpy.context.scene;s.frame_start=1;s.frame_end=frames;t0=time.time()
    bo=obj_('body',body[0][1],body[0][2]);bo.shape_key_add(name='0')
    for k,(t,v,_) in enumerate(body[1:],1):
        q=bo.shape_key_add(name=str(k));q.data.foreach_set('co',B(v).ravel())
    n=len(body)
    for k in range(1,n):
        q=bo.data.shape_keys.key_blocks[str(k)];q.slider_max=1
        for j,(t,_,_) in enumerate(body):q.value=1. if j==k else 0.;q.keyframe_insert('value',frame=1+t*frames*.5)
    c=bo.modifiers.new('c','COLLISION');bo.collision.thickness_outer=dist;bo.collision.thickness_inner=.02;bo.collision.cloth_friction=fric;bo.collision.damping=.9
    o=obj_('cloth',V,F)
    if goal is not None:
        o.shape_key_add(name='0');q=o.shape_key_add(name='g');q.data.foreach_set('co',B(goal).ravel());q.value=0;q.keyframe_insert('value',frame=1);q.value=1;q.keyframe_insert('value',frame=1+frames*.45)
    if pin is not None:
        g=o.vertex_groups.new(name='pin')
        for i in np.nonzero(pin>0)[0]:g.add([int(i)],float(pin[i]),'REPLACE')
    m=o.modifiers.new('cl','CLOTH');S=m.settings;S.quality=quality;S.mass=mass;S.tension_stiffness=S.compression_stiffness=tens;S.shear_stiffness=shear;S.bending_stiffness=bend;S.tension_damping=S.compression_damping=damp;S.shear_damping=damp;S.bending_damping=.6;S.air_damping=1.2;S.shrink_min=shrink
    if pin is not None:S.vertex_group_mass='pin';S.pin_stiffness=1.
    C=m.collision_settings;C.collision_quality=4;C.distance_min=dist*.6;C.use_self_collision=self_;C.self_distance_min=.006;m.point_cache.frame_start=1;m.point_cache.frame_end=frames
    for f in range(1,frames+1):
        s.frame_set(f)
        if log and f%20==0:print('ткань, кадр',f,round(time.time()-t0,1),'с',flush=True)
    v,_=grab(o);drop(o);drop(bo);return v
def cut(V,F,keep):
    F=[f for f in F if keep(V[list(f)].mean(0))];u=sorted({i for f in F for i in f});r={i:k for k,i in enumerate(u)};return V[u],[tuple(r[i] for i in f) for f in F]
def bodymesh(V,groups=('body',)):
    F=[f for f,g in zip(FACES,FG) if g in groups];u=sorted({i for f in F for i in f});r={i:k for k,i in enumerate(u)};return np.array(u),[tuple(r[i] for i in f) for f in F]
def edges_(F):
    # края полотна: рёбра, у которых грань только с одной стороны
    from collections import Counter
    c=Counter();
    for f in F:
        for a,b in zip(f,tuple(f[1:])+(f[0],)):c[(min(a,b),max(a,b))]+=1
    return [e for e,k in c.items() if k==1]
def hem_(V,F,it=14):
    # ступеньки по краю кроя выравниваем: точки края тянутся к соседям по краю
    E=edges_(F);nb={}
    for a,b in E:nb.setdefault(a,[]).append(b);nb.setdefault(b,[]).append(a)
    k=np.array([i for i,n in nb.items() if len(n)==2]);n=np.array([nb[i] for i in k]);V=V.copy()
    for _ in range(it):V[k]=V[k]*.4+V[n].mean(1)*.6
    # соседний ряд подтягиваем, чтобы клетки у края не сплющились
    adj=[set() for _ in V]
    for f in F:
        for a,b in zip(f,tuple(f[1:])+(f[0],)):adj[a].add(b);adj[b].add(a)
    bd=set(nb);ring={j for i in bd for j in adj[i]}-bd;ring2={j for i in ring for j in adj[i]}-bd-ring;mv=np.array(sorted(ring|ring2))
    for _ in range(6):V[mv]=V[mv]*.5+np.array([V[list(adj[i])].mean(0) for i in mv])*.5
    return V
