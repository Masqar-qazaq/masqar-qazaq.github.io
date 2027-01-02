# рука с рукавом глазами всадника и со стороны
import numpy as np,numba,sys;sys.path[:0]=['/home/claude/adam/kz','/home/claude/adam','/home/claude/folk/bpy']
import bpy,pickle,math,json
from mathutils import Vector,Matrix
import qol
from kozgal import NM,ID
M=np.array(json.load(open('/tmp/kam/poza.json'))['stoit']['M']).reshape(27,3,4)
d=pickle.load(open('/home/claude/adam/kz/fist.pkl','rb'));V=d['V'][qol.HV];S_=pickle.load(open('/home/claude/adam/suyek.pkl','rb'));W=np.array(S_['B']['m']['W'])[qol.HV];k=W[:,ID['larm_l']];w=np.zeros((len(V),27));w[:,ID['larm_l']]=k;w[:,ID['hand_l']]=1-k
K=pickle.load(open('/home/claude/adam/kz/kol.pkl','rb'));H=np.einsum('ij,jkl,il->ik',w,M,np.c_[V,np.ones(len(V))]);j=pickle.load(open('/home/claude/adam/kz/jeng_l.pkl','rb'));Q=K['G']
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
B=lambda v:np.c_[v[:,0],-v[:,2],v[:,1]];toB=lambda v:Vector(B(np.array(v,float)[None])[0])
def add(n,V,F,col,r=.6):
    m=bpy.data.meshes.new(n);m.from_pydata([tuple(p) for p in B(V)],[],[tuple(int(i) for i in t) for t in F]);m.polygons.foreach_set('use_smooth',[True]*len(F));o=bpy.data.objects.new(n,m);s.collection.objects.link(o);mt=bpy.data.materials.new(n);mt.use_nodes=True;b=mt.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=r;m.materials.append(mt)
mr=np.array([-1,1,1.])
add('hl',H,qol.HT,(.55,.32,.22));add('hr',H*mr,qol.HT[:,::-1],(.55,.32,.22));add('sl',Q,K['GF'],(.045,.07,.22),.8);add('sr',Q*mr,[f[::-1] for f in K['GF']],(.045,.07,.22),.8)
w_=bpy.data.worlds.new('w');s.world=w_;w_.use_nodes=True;w_.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.75,1);w_.node_tree.nodes['Background'].inputs[1].default_value=.8
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=2.4;l.rotation_euler=(math.radians(50),math.radians(25),0);s.collection.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=14;s.cycles.use_denoising=False;s.render.resolution_x=s.render.resolution_y=480
eye=np.array([0,2.39,-.07]);c=np.array([.12,1.93,.30])
V_=[('glaza',eye,np.array([0,1.95,.42]),38),('snaruji',c+[.75,.10,.1],c,50),('iznutri',c+[-.75,.15,.05],c,50),('sverhu',c+[0,.8,.02],c,50),('speredi',c+[.1,.12,.8],c,50),('snizu',c+[.2,-.7,.2],c,50)]
ims=[]
for k,(n,p,t,f) in enumerate(V_):
    z=(toB(p)-toB(t)).normalized();up=toB([0,1,0]) if abs(z.dot(toB([0,1,0])))<.95 else toB([0,0,1]);x=up.cross(z).normalized();y=z.cross(x);L=toB(p);cam.matrix_world=Matrix(((x.x,y.x,z.x,L.x),(x.y,y.y,z.y,L.y),(x.z,y.z,z.z,L.z),(0,0,0,1)));cam.data.lens=f*.6 if k==0 else f;s.render.filepath=f'/tmp/kam/r_{k}.png';bpy.ops.render.render(write_still=True);ims.append(s.render.filepath)
from PIL import Image
S=Image.new('RGB',(3*484,2*484),'white')
for k,i in enumerate(ims):S.paste(Image.open(i).convert('RGB'),((k%3)*484,(k//3)*484))
S.save(sys.argv[1])
