# упаковка фигур для сайта: координаты по 2 байта, часть тела и вещество, доля нижнего звена, затенение; рядом — упрощённая фигура для дали
import sys;sys.path.insert(0,'/home/claude/folk/bpy')
import bpy,pickle,json,base64,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ORD=['man','woman','elder','boy','girl','batyr','sitter','pyre'];out=[];tot=0
n=72;g=np.pi*(3-5**.5);S=np.array([[np.sqrt(1-(1-2*(i+.5)/n)**2)*np.cos(g*i),1-2*(i+.5)/n,np.sqrt(1-(1-2*(i+.5)/n)**2)*np.sin(g*i)] for i in range(n)])
def normals(V,F):
    N=np.zeros_like(V);a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]];q=np.cross(b-a,c-a)
    for k in range(3):np.add.at(N,F[:,k],q)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def shade(V,F):
    N=normals(V,F);t=BVHTree.FromPolygons([Vector(v) for v in V],[tuple(f) for f in F]);ao=np.zeros(len(V))
    for i,(v,m) in enumerate(zip(V,N)):
        o=v+m*.008;hit=0;w=0
        for s in S:
            k=s@m
            if k<.05:continue
            w+=k;r=t.ray_cast(Vector(o),Vector(s),.55)
            if r[0] is not None:hit+=k*(1-.6*r[3]/.55)
            elif s[1]<0 and -o[1]/s[1]<.8:hit+=k*.55*(1-(-o[1]/s[1])/.8)
        ao[i]=1-hit/max(w,1e-6)
    return ao
def islands(nv,F):
    p=np.arange(nv)
    def find(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    for a,b,c in F:
        a,b,c=find(a),find(b),find(c);p[b]=a;p[c]=a
    return np.array([find(i) for i in range(nv)])
def thin(V,F,k):
    m=bpy.data.meshes.new('t');m.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]);o=bpy.data.objects.new('t',m);bpy.context.collection.objects.link(o)
    d=o.modifiers.new('d','DECIMATE');d.ratio=k;d.use_collapse_triangulate=True;e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());q=e.to_mesh();q.calc_loop_triangles()
    A=np.array([v.co[:] for v in q.vertices]),np.array([t.vertices[:] for t in q.loop_triangles]);e.to_mesh_clear();bpy.data.objects.remove(o);bpy.data.meshes.remove(m);return A
def far(V,F,part,mat,w,ao):
    isl=islands(len(V),F);Vs=[];Fs=[];A=[];c=0
    for r in np.unique(isl):
        ix=np.where(isl==r)[0];mp=-np.ones(len(V),int);mp[ix]=range(len(ix));f=mp[F[isl[F[:,0]]==r]];pt=part[ix[0]];sz=np.ptp(V[ix],axis=0).max()
        if len(f)<14 or sz<.07:
            if sz<.07:continue
            v2,f2=V[ix],f
        else:v2,f2=thin(V[ix],f,max(10,len(f)*(.20 if pt!=1 else .24))/len(f))
        if not len(f2):continue
        near=np.array([ix[np.argmin(((V[ix]-v)**2).sum(1))] for v in v2]);Vs.append(v2);Fs.append(f2+c);A.append(near);c+=len(v2)
    V2,F2,A=np.concatenate(Vs),np.concatenate(Fs),np.concatenate(A);return V2,F2,part[A],mat[A],w[A],ao[A]
def pack(V,F,part,mat,w,ao):
    P=np.round(V*2000).astype('<i2');B=np.zeros((len(V),9),np.uint8);B[:,:6]=P.view(np.uint8).reshape(-1,6);B[:,6]=part*16+mat;B[:,7]=np.round(np.clip(w,0,1)*255);B[:,8]=np.round(np.clip(ao,0,1)*255)
    # порядок байтов: сначала все x, потом все y… так сжимается лучше
    return base64.b64encode(B.T.tobytes()).decode(),base64.b64encode(F.astype('<u2').tobytes()).decode()
for name in ORD:
    d=pickle.load(open(f'{name}.pkl','rb'));V=d['V'].copy();F=np.array(d['F']);M=d['mat'].copy();part=d['part'];w=np.asarray(d['w'],float)
    if name=='girl':M[M==8]=1
    if name=='pyre':
        isl=islands(len(V),F)
    if name=='batyr':M[(M==8)&((part==6)|((part==1)&(V[:,1]>d['k']['top']+.02)))]=1
    # лицом наружу: у зеркальной руки обход вершин обратный
    isl=islands(len(V),F)
    for r_ in np.unique(isl):
        t=isl[F[:,0]]==r_;c=V[isl==r_].mean(0);a,b,e=V[F[t,0]]-c,V[F[t,1]]-c,V[F[t,2]]-c
        if (a*np.cross(b,e)).sum()<0:F[t]=F[t][:,::-1]
    # зимняя шапка не должна затенять лицо летом: тело считаем без неё
    ao=shade(V,F);cold=np.isin(M,[12,13])
    if cold.any():
        ix=np.where(~cold)[0];mp=-np.ones(len(V),int);mp[ix]=range(len(ix));ao[ix]=shade(V[ix],mp[F[~cold[F[:,0]]]])
    ao[(part==1)&(M==2)]=np.maximum(ao[(part==1)&(M==2)],.70);J=d.get('q');r=lambda v:[round(float(x),4) for x in v];vb,ib=pack(V,F,part,M,w,ao);L=far(V,F,part,M,w,ao);vf,jf=pack(*L)
    if J is None:
        z=[0,0,0];m=dict(n=name,h=1,v=vb,i=ib,v2=vf,i2=jf,hip=[0,1,0],knee=z,sl=z,el=z,er=z,neck=z,waist=0,hem=0,eye=[0,9,0],mouth=z,top=1,chin=0,hc=0);out.append(m);tot+=len(vb)+len(ib)+len(vf)+len(jf);print(name,len(V),len(F),'даль',len(L[0]),len(L[1]));continue
    rob=V[(part==0)&np.isin(M,[0,5])];m=dict(n=name,h=d['h'],v=vb,i=ib,v2=vf,i2=jf,hip=r(J['hip_l']),knee=r(J['knee_l']),sl=r(J['sh_l']),el=r(J['el_l']),er=r(J['el_r']),neck=r(J['neck']),waist=round(float(J['sp'][1]),4),hem=round(float(rob[:,1].min()),4),eye=r(d['eyes'][0]),mouth=r(d['mouth']),top=round(float(d['k']['top']),4),chin=round(float(d['k']['chin']),4),hc=round(float(d['k']['cz']),4))
    if d['shield']:m['shield']=[r(d['shield'][0]),r(d['shield'][1]),d['shield'][2]]
    pickle.dump(dict(V=L[0],F=L[1],part=L[2],mat=L[3]),open(f'{name}_far.pkl','wb'))
    out.append(m);k=len(vb)+len(ib)+len(vf)+len(jf);tot+=k;print(name,len(V),len(F),'даль',len(L[0]),len(L[1]),'байт',k)
json.dump(out,open('folk.json','w'),separators=(',',':'));print('всего',tot)
