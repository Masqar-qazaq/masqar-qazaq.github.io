# головы: одна и та же сетка на всех, разные формы; сглаживаем делением и сохраняем для лёгкой сборки (bas_b.py)
from kiim import *;from better import BET;import pickle,mh
from tik import BODY
def island():
    # лист головы в развёртке: всё, что связано с кончиком носа
    F=[i for i,g in enumerate(FG) if g=='body'];par={}
    def find(a):
        while par.setdefault(a,a)!=a:par[a]=par[par[a]];a=par[a]
        return a
    for i in F:
        u=FUV[i]
        for b in u[1:]:par[find(b)]=find(u[0])
    # нос: самая передняя точка головы
    V=shape({'asian-male-young':1});h=V[ids('body')];k=ids('body')[np.argmax(h[:,2]*(h[:,1]>h[:,1].max()-.25))];r=None
    for i in F:
        if k in FACES[i]:r=find(FUV[i][0])
    return [i for i in F if find(FUV[i][0])==r]
ISL=island();_S=BODY['m']();_H=heads(_S)[0]['neck_01'];NECK=[i for i,g in enumerate(FG) if g=='body' and i not in set(ISL) and _S[FACES[i]][:,1].min()>_H[1]-.045 and np.abs(_S[FACES[i]][:,0]).max()<.088];ISL=ISL+NECK;print('шея, граней',len(NECK));uvs=np.array([UV0[u] for i in ISL for u in FUV[i]]);print('граней',len(ISL),'развёртка',uvs.min(0).round(3),uvs.max(0).round(3))
# точка = (вершина, точка развёртки): по швам развёртки сетка разрезана
key={};F=[]
for i in ISL:F.append(tuple(key.setdefault((a,b),len(key)) for a,b in zip(FACES[i],FUV[i])))
KV=np.array([k[0] for k in key]);KU=np.array([k[1] for k in key]);print('точек',len(KV))
def subdiv(V,n=1):
    # сглаживаем неразрезанную сетку, чтобы швы не разошлись; порядок точек у всех голов один
    r=sorted(set(KV.tolist()));m={i:j for j,i in enumerate(r)};me=bpy.data.meshes.new('h');me.from_pydata([tuple(p) for p in B(V[r])],[],[tuple(m[i] for i in FACES[f]) for f in ISL]);me.update();l=me.uv_layers.new(name='uv');l.data.foreach_set('uv',np.concatenate([UV0[FUV[f]] for f in ISL]).ravel().astype(np.float32));o=bpy.data.objects.new('h',me);bpy.context.scene.collection.objects.link(o);s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=n;s.boundary_smooth='PRESERVE_CORNERS' if False else 'ALL';s.uv_smooth='NONE'
    d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);q=e.to_mesh();v=np.zeros(len(q.vertices)*3);q.vertices.foreach_get('co',v);u=np.zeros(len(q.loops)*2);q.uv_layers[0].data.foreach_get('uv',u);G=[tuple(p.vertices) for p in q.polygons];nn=np.zeros(len(q.vertices)*3);q.vertices.foreach_get('normal',nn);e.to_mesh_clear();drop(o);return I(v.reshape(-1,3)),u.reshape(-1,2),G,I(nn.reshape(-1,3))
bpy.ops.wm.read_factory_settings(use_empty=True);out={}
for n,(p,sk,br) in BET.items():
    sx='k' if n in('ul','qyz') else 'f' if n in('zha','ana','kelin','aje') else 'm';S=BODY[sx]();HS,_=heads(S);V=shape(p);V=V*(S[ids('body')][:,1].max()/V[ids('body')][:,1].max());H,_=heads(V);V=V-H['head']+HS['head'];v,u,g,nn=subdiv(V)
    ey={}
    for c in'lr':
        b=V[ids(f'helper-{c}-eye')];ey[c]=dict(c=(b.max(0)+b.min(0))/2,r=float((b.max(0)-b.min(0))[0]/2),l1=V[ids(f'helper-{c}-eyelashes-1')],l2=V[ids(f'helper-{c}-eyelashes-2')])
    from kor import Proxy
    q=Proxy(A+f'eyebrows/eyebrow{br:03d}/eyebrow{br:03d}.mhclo');out[n]=dict(sex=sx,V=v,N=nn,eye=ey,brow=dict(V=q.fit(V),F=q.F,uv=q.uv,FU=q.FU,n=br),skin=sk,neck=HS['neck_01'],head=HS['head'],top=v[:,1].max());print(n,sx,len(v),'верх',round(float(v[:,1].max()),3),'глаз',ey['l']['c'].round(3),round(ey['l']['r'],4))
base=shape(BET['er'][0]);M={}
for k,t in dict(blink={'expression/units/asian/eye-closure':1.},smile={'expression/units/asian/mouth-corner-puller':1.,'expression/units/asian/mouth-retraction':.3},talk={'expression/units/asian/mouth-open':1.}).items():
    d=np.zeros_like(V0)
    for a,b in t.items():
        for m in([a] if 'targets/'+a+'.index' in mh._N else [a.replace('eye-','eye-left-'),a.replace('eye-','eye-right-')]):d+=target(m)*b
    L_=globals().setdefault('LSH',{1:np.zeros((len(ids('helper-l-eyelashes-1')),3)),2:np.zeros((len(ids('helper-l-eyelashes-2')),3))})
    if k=='blink':LSH[1]=d[ids('helper-l-eyelashes-1')]/10.;LSH[2]=d[ids('helper-l-eyelashes-2')]/10.
    v0,_,_,_=subdiv(base);v1,_,_,_=subdiv(base+d/10.);M[k]=v1-v0;print(k,'сдвиг, мм',round(float(np.linalg.norm(M[k],axis=1).max()*1000),1))
M['lash']=LSH;pickle.dump(dict(H=out,uv=u,F=g,morph=M,nneck=len(NECK)),open('bas_a.pkl','wb'));print('готово',len(g))
