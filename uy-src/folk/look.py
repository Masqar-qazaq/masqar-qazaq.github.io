# снимок модели: виды спереди, сбоку, сзади
import sys;sys.path.insert(0,'/home/claude/folk/bpy')
import bpy,numpy as np,math
def scene(w=360,h=560,samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=samples;s.cycles.device='CPU';s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.use_denoising=False
    s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.75,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.9
    l=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN'));l.data.energy=2.6;l.data.angle=.1;l.rotation_euler=(math.radians(50),0,math.radians(35));s.collection.objects.link(l);return s
def add(name,V,F,col=None,colors=None,smooth=True):
    m=bpy.data.meshes.new(name);m.from_pydata([(x,-z,y) for x,y,z in V],[],[list(f) for f in F]);m.update()
    if smooth:
        for p in m.polygons:p.use_smooth=True
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);mt=bpy.data.materials.new(name);mt.use_nodes=True;b=mt.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.85
    if colors is not None:
        a=m.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[colors,np.ones(len(colors))].astype(np.float32).ravel());n=mt.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name='Col';mt.node_tree.links.new(n.outputs['Color'],b.inputs['Base Color'])
    else:b.inputs['Base Color'].default_value=(*(col or (.7,.6,.5)),1)
    m.materials.append(mt);return o
def shoot(path,az=0,el=8,dist=4.2,aim=.9,fov=26):
    s=bpy.context.scene;c=bpy.data.objects.get('cam') or bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))
    if c.name not in s.collection.objects:s.collection.objects.link(c)
    c.data.angle=math.radians(fov);a,e=math.radians(az),math.radians(el);P=np.array([math.sin(a)*math.cos(e)*dist,-math.cos(a)*math.cos(e)*dist,aim+math.sin(e)*dist]);c.location=P
    from mathutils import Vector
    c.rotation_euler=(Vector((0,0,aim))-Vector(P)).to_track_quat('-Z','Y').to_euler();s.camera=c;s.render.filepath=path;bpy.ops.render.render(write_still=True)
