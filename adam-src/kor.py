# портрет головы в Cycles: смотрим, похожа ли она на человека, ещё до переноса на сайт
import sys;sys.path.insert(0,'/home/claude/folk/bpy')
import bpy,numpy as np,math
from mathutils import Vector
from mh import *
def tex(nt,path,uv=None,cs='sRGB'):
    n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(path,check_existing=True);n.image.colorspace_settings.name=cs;return n
def mesh(name,V,F,uv=None,FU=None,sub=0):
    m=bpy.data.meshes.new(name);m.from_pydata([(x,-z,y) for x,y,z in V],[],[list(f) for f in F]);m.update()
    if uv is not None:
        l=m.uv_layers.new(name='uv');l.data.foreach_set('uv',np.concatenate([uv[u] for u in FU]).ravel().astype(np.float32))
    m.polygons.foreach_set('use_smooth',[True]*len(m.polygons));o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o)
    if sub:s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=sub
    return o
def mat(o,name):
    m=bpy.data.materials.new(name);m.use_nodes=True;o.data.materials.append(m);nt=m.node_tree;return nt,nt.nodes['Principled BSDF']
def scene(w=420,h=520,samples=40):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.device='CPU';s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.use_denoising=False;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92;s.view_settings.view_transform='AgX'
    s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;b=s.world.node_tree.nodes['Background'];b.inputs[0].default_value=(.42,.52,.75,1);b.inputs[1].default_value=.55
    def area(p,e,sz,c):
        l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=sz;l.color=c;o=bpy.data.objects.new('a',l);o.location=p;s.collection.objects.link(o);return o
    s['aim']=0;L=[area((-1.1,-1.3,.7),26,.7,(1,.86,.70)),area((1.4,.8,.5),22,.5,(1,.62,.40)),area((1.2,-1.6,.1),5,1.4,(.65,.78,1))];return s,L
def shoot(path,c,az=0,el=3,dist=1.15,fov=17,L=()):
    s=bpy.context.scene;o=bpy.data.objects.get('cam') or bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))
    if o.name not in s.collection.objects:s.collection.objects.link(o)
    o.data.angle=math.radians(fov);a,e=math.radians(az),math.radians(el);C=Vector((c[0],-c[2],c[1]));P=C+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist;o.location=P;o.rotation_euler=(C-P).to_track_quat('-Z','Y').to_euler();s.camera=o
    for l in L:
        if 'p0' not in l:l['p0']=list(l.location)
        l.location=Vector(l['p0'])+C;l.rotation_euler=(C-l.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=path;bpy.ops.render.render(write_still=True)
EYE=Proxy(A+'eyes/high-poly/high-poly.mhclo')
def head(V,skin,brow=1,lash=1,sub=2,at=.16):
    # только голова, шея и плечи; под одеждой остальное не нужно
    Y=joint(V,'neck')[1]-at;F=[];U=[]
    for f,u,g in zip(FACES,FUV,FG):
        if g=='body' and V[f][:,1].min()>Y:F.append(f);U.append(u)
    r=sorted({i for f in F for i in f});k={i:j for j,i in enumerate(r)};o=mesh('head',V[r],[[k[i] for i in f] for f in F],UV0,U,sub)
    nt,b=mat(o,'skin');t=tex(nt,SKIN[skin]);L=nt.links;L.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.48;b.inputs['Subsurface Weight'].default_value=.18;b.inputs['Subsurface Radius'].default_value=(.010,.0045,.002);b.inputs['Subsurface Scale'].default_value=1.
    bw=nt.nodes.new('ShaderNodeRGBToBW');bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.35;bp.inputs['Distance'].default_value=.0016;L.new(t.outputs[0],bw.inputs[0]);L.new(bw.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    e=mesh('eyes',EYE.fit(V),EYE.F,EYE.uv,EYE.FU,1);nt,b=mat(e,'eye');t=tex(nt,A+'eyes/materials/brown_eye.png');nt.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.06;nt.links.new(t.outputs[1],b.inputs['Alpha'])
    for kind,n in(('eyebrows',brow),('eyelashes',lash)):
        if not n:continue
        nm=('eyebrow%03d'%n) if kind=='eyebrows' else('eyelashes%02d'%n);p=Proxy(A+f'{kind}/{nm}/{nm}.mhclo');q=mesh(nm,p.fit(V),p.F,p.uv,p.FU);nt,b=mat(q,nm);t=tex(nt,A+f'{kind}/{nm}/{nm}.png');nt.links.new(t.outputs[1],b.inputs['Alpha']);nt.links.new(t.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.7
    return o
