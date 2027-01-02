# посмотреть кисть с нескольких сторон: python3 vid.py вывод.png
import numpy as np,numba,sys;sys.path[:0]=['/home/claude/adam/kz','/home/claude/adam','/home/claude/folk/bpy']
import bpy,numpy as np,pickle,math
from mathutils import Vector
import qol
d=pickle.load(open('/home/claude/adam/kz/fist.pkl','rb'));V=d['V'][qol.HV];T=qol.HT;A=d['A'];c=d['P']['middle_01_l']+A['n']*.025
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
B=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]]
m=bpy.data.meshes.new('h');m.from_pydata([tuple(p) for p in B(V)],[],[tuple(int(i) for i in t) for t in T]);m.polygons.foreach_set('use_smooth',[True]*len(T));o=bpy.data.objects.new('h',m);s.collection.objects.link(o)
mt=bpy.data.materials.new('k');mt.use_nodes=True;b=mt.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.55,.32,.22,1);b.inputs['Roughness'].default_value=.55;m.materials.append(mt)
if len(sys.argv)>2:
    q=pickle.load(open(sys.argv[2],'rb'))
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.75,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=2.6;l.rotation_euler=(math.radians(40),math.radians(20),0);s.collection.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.lens=85
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.resolution_x=s.render.resolution_y=360;s.cycles.device='CPU'
C=Vector(B(c[None])[0]);ims=[]
toB=lambda v:Vector(B(np.array(v)[None])[0]);f,n,t=(toB(A[k]) for k in'fnt')
# сверху (на большой палец), сверху-сзади (как видит всадник), снаружи (тыл), изнутри (ладонь), спереди (костяшки), снизу
views=[('sverhu',t),('glaza',t*.80-f*.60),('tyl',-n),('ladon',n),('speredi',f),('sniz',-t)]
for k,(nm,dr) in enumerate(views):
    dr=dr.normalized();cam.location=C+dr*.42;up=f if abs(dr.dot(t))>.7 else t;z=dr;x=up.cross(z).normalized();y=z.cross(x)
    from mathutils import Matrix
    cam.matrix_world=Matrix(((x.x,y.x,z.x,cam.location.x),(x.y,y.y,z.y,cam.location.y),(x.z,y.z,z.z,cam.location.z),(0,0,0,1)))
    s.render.filepath=f'/tmp/kam/k_{k}.png';bpy.ops.render.render(write_still=True);ims.append(s.render.filepath)
from PIL import Image
S=Image.new('RGB',(3*364,2*364),'white')
for k,i in enumerate(ims):S.paste(Image.open(i).convert('RGB'),((k%3)*364,(k//3)*364))
S.save(sys.argv[1])
