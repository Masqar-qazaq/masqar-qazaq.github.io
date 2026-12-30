# люди аула: одежда поверх тела MakeHuman, потом упрощаем для телефона. Запуск: python3 make_folk.py [кого...]
import sys,json;sys.path.insert(0,'/home/claude/folk')
from look import *;from human import *
import bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
# вещества: 0 халат, 1 отделка, 2 кожа, 3 мех и волосы, 4 белая ткань, 5 железо, 6 сапоги, 7 дерево, 8 золото и красное, 9 седина
# части: 0 туловище с полами, 1 голова, 2 левая рука, 3 правая рука, 4 левая нога, 5 правая нога, 6 неподвижное
def sub(V,test,groups=('body',)):
    F=[f for f,g in zip(FACES,FG) if g in groups and test(f)];u=sorted({i for f in F for i in f});r={i:k for k,i in enumerate(u)};return V[u].copy(),[[r[i] for i in f] for f in F],np.array(u)
def mk(V,F):
    m=bpy.data.meshes.new('m');m.from_pydata([tuple(v) for v in V],[],[tuple(f) for f in F]);m.update();o=bpy.data.objects.new('m',m);bpy.context.scene.collection.objects.link(o);return o
def grab_mesh(o):
    d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);m=e.to_mesh();m.calc_loop_triangles();V=np.array([v.co[:] for v in m.vertices]);F=[list(t.vertices) for t in m.loop_triangles];e.to_mesh_clear();return V,F
def drop(o): bpy.data.objects.remove(o,do_unlink=True)
def caps(o):
    b=bmesh.new();b.from_mesh(o.data);bmesh.ops.holes_fill(b,edges=[e for e in b.edges if e.is_boundary],sides=0);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(o.data);b.free()
def normals(V,F):
    n=np.zeros_like(V)
    for f in F:
        for k in range(1,len(f)-1):
            a,b,c=f[0],f[k],f[k+1];q=np.cross(V[b]-V[a],V[c]-V[a])
            for i in(a,b,c):n[i]+=q
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def relax(V,F,it,k=.5,keep=None):
    nb=[set() for _ in V]
    for f in F:
        for a,b in zip(f,list(f[1:])+[f[0]]):nb[a].add(b);nb[b].add(a)
    nb=[np.array(sorted(s)) for s in nb];V=V.copy()
    for _ in range(it):
        M=np.array([V[s].mean(0) if len(s) else V[i] for i,s in enumerate(nb)]);V=V+(M-V)*k*(1 if keep is None else keep[:,None])
    return V
def union(parts,voxel=.013,smooth=4,tris=400):
    V=[];F=[];n=0
    for v,f in parts:
        o=mk(v,f);caps(o);a=np.array([q.co[:] for q in o.data.vertices]);V.append(a);F+=[[i+n for i in p.vertices] for p in o.data.polygons];n+=len(a);drop(o)
    o=mk(np.concatenate(V),F);r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=voxel;s=o.modifiers.new('s','SMOOTH');s.iterations=smooth;s.factor=.5
    v,f=grab_mesh(o);drop(o);return thin(v,f,tris)
def thin(V,F,tris):
    o=mk(V,F);n=sum(len(f)-2 for f in F)
    if n>tris:d=o.modifiers.new('d','DECIMATE');d.ratio=tris/n
    v,f=grab_mesh(o);drop(o);return v,f
def rings(L,n=14,cap=True,a0=0,a1=2*np.pi,wave=None):
    # L: [(y, rx, rz, cx, cz)] снизу вверх
    V=[];F=[];full=abs(a1-a0-2*np.pi)<1e-6;m=n if full else n+1
    for j,(y,rx,rz,cx,cz) in enumerate(L):
        for i in range(m):
            t=a0+(a1-a0)*i/n;w=wave(t,j/(len(L)-1)) if wave else 1;V.append((cx+np.sin(t)*rx*w,y,cz+np.cos(t)*rz*w))
    for j in range(len(L)-1):
        for i in range(n):
            a=j*m+i;b=j*m+(i+1)%m;F.append([a,b,b+m,a+m])
    if cap and full:
        V.append((L[-1][3],L[-1][0],L[-1][4]));t=len(V)-1;k=(len(L)-1)*m
        for i in range(n):F.append([k+i,k+(i+1)%m,t])
        V.append((L[0][3],L[0][0],L[0][4]));t=len(V)-1
        for i in range(n):F.append([(i+1)%m,i,t])
    return np.array(V,float),F
def rod(a,b,r0,r1=None,n=6):
    a=np.array(a,float);b=np.array(b,float);r1=r0 if r1 is None else r1;d=(b-a)/np.linalg.norm(b-a);x=np.cross(d,[0,0,1.]) if abs(d[2])<.9 else np.cross(d,[1.,0,0]);x/=np.linalg.norm(x);y=np.cross(d,x);V=[];F=[]
    for p,r in((a,r0),(b,r1)):
        for i in range(n):t=2*np.pi*i/n;V.append(p+(x*np.cos(t)+y*np.sin(t))*r)
    for i in range(n):F.append([i,(i+1)%n,n+(i+1)%n,n+i])
    F.append(list(range(n))[::-1]);F.append([n+i for i in range(n)]);return np.array(V),F
class Man:
    def __init__(s,parts,height,spread=.10,elbow=.30,legs=.085,arms=None):
        V=body(parts);h=V[ids('body')][:,1].max();V*=height/h;q=joints(V);R={}
        for k,sg in(('l',1),('r',-1)): # ноги ставим рядом
            a=np.arctan2(abs(q['ankle_'+k][0])-legs,q['hip_'+k][1]);R['thigh_'+k]=(rot([0,0,1],-sg*a),q['hip_'+k],None);R['calf_'+k]=(np.eye(3),q['knee_'+k],'thigh_'+k);R['foot_'+k]=(rot([0,0,1],sg*a),q['ankle_'+k],'calf_'+k)
        V=lbs(V,q,R);V[:,1]-=V[ids('body')][:,1].min()
        s.rest=V;s.h=height;s.V=stand(V,spread,elbow) if arms is None else arms(V);s.q=joints(s.V);s.P=[]
    def put(s,V,F,part,mat,w=None): # w — доля нижнего звена: предплечье, голень
        n=len(V);s.P.append((np.array(V,float),[list(f) for f in F],np.full(n,part),np.full(n,mat) if np.isscalar(mat) else np.array(mat),np.zeros(n) if w is None else np.array(w,float)))
    # покров от шеи до подола: туловище и юбка одной поверхностью
    def robe(s,hem,flare=.12,puff=.022,tris=420,mat=0,fold=.03,low=None,seed=1):
        V=s.V;q=s.q;wa=q['sp'][1];arm=WM[:,2:6].sum(1);hip=q['hip_l'][1]
        v,f,u=sub(V,lambda f:np.mean(arm[f])<.68 and np.mean(V[f,1])>hip-.02*s.h,('helper-tights',));N=normals(v,f);v=relax(v+N*puff,f,8,.5)
        k,g,_=sub(V,lambda f:True,('helper-skirt',));y0,y1=k[:,1].min(),k[:,1].max();t=(y1-k[:,1])/(y1-y0);top=wa+.01*s.h;k[:,1]=top-(top-hem)*t;c=np.array([0,0,k[:,2].mean()]);a=np.arctan2(k[:,0],k[:,2]-c[2]);r=1+flare*t+fold*t*(np.sin(6*a+seed)+.6*np.sin(11*a+seed*2.3));k[:,0]*=r*(1.02);k[:,2]=c[2]+(k[:,2]-c[2])*r*1.03
        v2,f2=union([(v,f),(k,g)],.012*s.h/1.7,5,tris);s.put(v2,f2,0,mat);return s
    def sleeves(s,puff=.018,cuff=.02,tris=80,mat=0,upto=.965):
        V=s.V;arm=WM[:,2:6].sum(1)
        for k,p,a,b in(('l',2,2,3),('r',3,4,5)):
            sh,el,ha=s.q['sh_'+k],s.q['el_'+k],s.q['ha_'+k];L=np.linalg.norm(ha-el);d=(ha-el)/L
            along=(V-el)@d/L;side=1 if k=='l' else -1
            v,f,u=sub(V,lambda f:np.mean(WM[f][:,[a,b]].sum(1))>.20 and np.mean(along[f])<upto,('helper-tights',));N=normals(v,f);t=np.clip((v-el)@d/L,0,1);v=relax(v+N*(puff+cuff*t[:,None]),f,4,.5)
            w=np.clip(((v-el)@d)/(.10*s.h/1.7)*.5+.5,0,1);o=mk(v,f);caps(o);v3,f3=grab_mesh(o);drop(o);v3,f3=thin(v3,f3,tris);w=np.clip(((v3-el)@d)/(.12*s.h/1.7)*.5+.5,0,1);s.put(v3,f3,p,mat,w)
        return s
    def hands(s,tris=60,curl=(.75,.75)): # кисть спокойная: пальцы вместе и чуть согнуты; curl — насколько согнуты у левой и правой, в радианах
        V=s.V
        for i,(k,p) in enumerate((('l',2),('r',3))):
            el,ha=s.q['el_'+k],s.q['ha_'+k];L=np.linalg.norm(ha-el);d=(ha-el)/L;al=(V-el)@d/L;b=3 if k=='l' else 5
            v,f,u=sub(V,lambda f:np.mean(WM[f][:,b])>.9 and np.mean(al[f])>.90);t=(v-ha)@d;tip=v[t>t.max()*.7].mean(0);x=tip-ha;x/=np.linalg.norm(x);q=v[(v-ha)@x>.25*t.max()];c=q.mean(0);r=q-c;r=r-np.outer(r@x,x);w,E=np.linalg.eigh(r.T@r);y=E[:,2];z=np.cross(x,y)
            back=np.array([-1. if k=='l' else 1.,0,0]) if d[1]<-.6 else np.array([0,-1.,0])
            if z@back<0:z=-z
            H=((v-ha)@x).max();u0=(v-ha)@x/H;yy=(v-c)@y;kn=np.clip((u0-.42)/.22,0,1);v=v-np.outer(yy*kn*.52,y)
            s.__dict__.setdefault('hand',{})[k]=dict(o=ha+x*(.46*H)+y*((c-ha)@y)+z*((c-ha)@z)*.6,x=x.copy(),y=y.copy(),z=z.copy(),A=curl[i]*.45) # костяшки: место, вдоль пальцев, поперёк, куда смотрит ладонь
            # сгибаем пальцы к ладони двумя суставами
            for at,share in((.46,.45),(.70,.55)):
                o=ha+x*(at*H)+y*((c-ha)@y)+z*((c-ha)@z)*.6;m=np.clip(((v-ha)@x/H-at)/.06,0,1) if at<.5 else np.clip((u0-at)/.06,0,1);A=curl[i]*share*m;e=v-o;px,pz=e@x,e@z;ca,sa=np.cos(A),np.sin(A)
                v=v+np.outer(px*ca-pz*sa-px,x)+np.outer(px*sa+pz*ca-pz,z)
            o=mk(v,f);caps(o);v,f=grab_mesh(o);drop(o);v,f=thin(v,f,tris);s.put(v,f,p,2,np.ones(len(v)))
        return s
    def legs(s,puff=.012,tris=70,mat=6,top=.62):
        V=s.V
        for k,p,b in(('l',4,(7,8)),('r',5,(10,11))):
            kn=s.q['knee_'+k]
            v,f,u=sub(V,lambda f:np.mean(WM[f][:,list(b)+([b[0]-1] if top>.7 else [])].sum(1))>.5 and np.mean(V[f,1])<kn[1]*(top+.4),('helper-tights',));N=normals(v,f);v=relax(v+N*puff,f,3,.5);v[:,1]=np.maximum(v[:,1],0);o=mk(v,f);caps(o);v,f=grab_mesh(o);drop(o);v,f=thin(v,f,tris);s.put(v,f,p,mat,np.ones(len(v)))
        return s
    def head(s,tris=300,mat=2,cut=None):
        V=s.V;ny=s.q['neck'][1]
        v,f,u=sub(V,lambda f:np.mean(WM[f][:,1])>.35 and (cut is None or np.mean(V[f,1])<cut));o=mk(v,f);caps(o);v,f=grab_mesh(o);drop(o);v,f=thin(v,f,tris);s.put(v,f,1,mat);return s
    def box(s):
        V=s.V;i=[k for k in ids('body') if WM[k,1]>.9];v=V[i];return v.min(0),v.max(0)
