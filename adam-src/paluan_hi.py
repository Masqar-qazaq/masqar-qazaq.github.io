# подробная кожа палуана: торс, руки, шея, кисти — сглаженное деление в Blender, развёртка снимка сохраняется. python3 paluan_hi.py -> paluan_hi.npz
import sys;sys.path.insert(0,'/home/claude/folk/bpy')
import bpy,numpy as np,pickle
sys.path.insert(0,'/home/claude/adam')
from kozgal import ID,NM
S=pickle.load(open('/home/claude/adam/suyek.pkl','rb'));B=S['B']['p'];V,W=B['V'],B['W'];UV=S['UV'];HB=[ID[n+s] for n in('hand','fa','fb','th') for s in('_l','_r')];hk=W[:,HB].sum(1);pv=B['piv'];nk,hd=pv[ID['neck']],pv[ID['head']]
# верх — под челюстью: спереди ниже, к затылку выше
top=lambda p:p[1]<1.562+(.052-p[2])*.44
low=pv[ID['spine1']][1]-.030;AR=[ID[n+s_] for n in('uarm','larm','hand','fa','fb','th') for s_ in('_l','_r')]
F=[];U=[];H=[]
for f,u in zip(S['F'],S['FU']):
    q=V[f];hand=min(hk[i] for i in f)>.12 and UV[u][:,1].max()<.30
    if q[:,1].min()<low and not hand and W[f][:,AR].sum(1).min()<.5 or not all(top(p) for p in q) or W[f][:,ID['head']].min()>.80:continue
    F.append(f);U.append(u);H.append(hand)
v_,inv=np.unique(np.concatenate([np.ravel(f) for f in F]),return_inverse=True);o=0;G=[]
for f in F:G.append([int(x) for x in inv[o:o+len(f)]]);o+=len(f)
me=bpy.data.meshes.new('p');me.from_pydata([tuple(x) for x in V[v_]],[],G);uv=me.uv_layers.new(name='u');k=0
for f,u in zip(G,U):
    for a in u:uv.data[k].uv=UV[a];k+=1
hatt=me.attributes.new('hand','FLOAT','POINT');hv=np.zeros(len(v_))
for f,h in zip(G,H):
    if h:hv[f]=1
hatt.data.foreach_set('value',hv);ob=bpy.data.objects.new('p',me);bpy.context.collection.objects.link(ob);m=ob.modifiers.new('s','SUBSURF');m.levels=2;m.render_levels=2;m.uv_smooth='PRESERVE_BOUNDARIES'
dg=bpy.context.evaluated_depsgraph_get();e=ob.evaluated_get(dg).to_mesh();e.calc_loop_triangles();X=np.zeros(len(e.vertices)*3);e.vertices.foreach_get('co',X);X=X.reshape(-1,3);T=np.zeros(len(e.loop_triangles)*3,np.int32);e.loop_triangles.foreach_get('vertices',T);L=np.zeros(len(e.loop_triangles)*3,np.int32);e.loop_triangles.foreach_get('loops',L);Q=np.zeros(len(e.loops)*2);e.uv_layers[0].data.foreach_get('uv',Q);Q=Q.reshape(-1,2);h=np.zeros(len(e.vertices));e.attributes['hand'].data.foreach_get('value',h)
np.savez('/home/claude/adam/paluan_hi.npz',V=X,T=T.reshape(-1,3),UV=Q[L].reshape(-1,3,2),hand=h);print('точек',len(X),'граней',len(T)//3,'низ',X[:,1].min().round(3),'верх',X[:,1].max().round(3))
