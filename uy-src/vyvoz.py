# упаковка людей для юрты: координаты по 2 байта, часть и вещество отдельно, доля нижнего звена, затенение
import sys;sys.path.insert(0,'/home/claude/folk/bpy')
import bpy,pickle,json,base64,numpy as np,zlib
from mathutils.bvhtree import BVHTree
from mathutils import Vector
n=90;g=np.pi*(3-5**.5);S=np.array([[np.sqrt(1-(1-2*(i+.5)/n)**2)*np.cos(g*i),1-2*(i+.5)/n,np.sqrt(1-(1-2*(i+.5)/n)**2)*np.sin(g*i)] for i in range(n)])
def normals(V,F):
    N=np.zeros_like(V);a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]];q=np.cross(b-a,c-a)
    for k in range(3):np.add.at(N,F[:,k],q)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def shade(V,F,block=None,reach=.42,only=None):
    N=normals(V,F);B=F if block is None else F[block];t=BVHTree.FromPolygons([Vector(v) for v in V],[tuple(int(x) for x in f) for f in B]);ao=np.zeros(len(V))
    for i in (range(len(V)) if only is None else only):
        v,m=V[i],N[i];o=Vector(v+m*.006);hit=0;w=0
        for s in S:
            k=s@m
            if k<.05:continue
            w+=k;r=t.ray_cast(o,Vector(s),reach)
            if r[0] is not None:hit+=k*(1-.6*r[3]/reach)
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
def weld(V,part,mat,w,ao,F):
    # убрать вершины, которыми никто не пользуется, и расположить их в порядке обхода: так сжимается лучше
    seen=-np.ones(len(V),int);o=[]
    for f in F.ravel():
        if seen[f]<0:seen[f]=len(o);o.append(f)
    o=np.array(o);return V[o],part[o],mat[o],w[o],ao[o],seen[F]
out={};tot=0
for name in ['er','qart','kelin','kelin2','aje','qyz','bala','bope']:
    d=pickle.load(open(f'kisi/{name}.pkl','rb'));V=d['V'].copy();F=np.array(d['F']);M=np.asarray(d['mat']).copy();part=np.asarray(d['part']);w=np.asarray(d['w'],float)
    area=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);F=F[area>1e-9]
    isl=islands(len(V),F)
    for r_ in np.unique(isl[F[:,0]]):
        t=isl[F[:,0]]==r_;c=V[isl==r_].mean(0);a,b,e=V[F[t,0]]-c,V[F[t,1]]-c,V[F[t,2]]-c
        if (a*np.cross(b,e)).sum()<0:F[t]=F[t][:,::-1]
    # съёмные шапки и вторая пара кистей не должны затенять остальное
    loose=np.isin(M[F[:,0]],[15,17,18,19,21,23]+([16] if name in('qart',) else []));ao=shade(V,F,~loose)
    for g_ in ([15],[17,18],[19],[21],[23],[16]): # каждая шапка затеняется сама по себе, а не другой шапкой поверх неё
        q_=loose&np.isin(M[F[:,0]],g_)
        if q_.any():lv=np.unique(F[q_]);ao[lv]=shade(V,F,(~loose)|q_,only=lv)[lv]
    fc=(part==1)&(M==2);ao[fc]=np.maximum(ao[fc],.62);ao[(part==1)&(M==5)]=.92;sl=((part==2)|(part==3))&(M==0);ao[sl]=np.maximum(ao[sl],.62);ao[(part==1)&(M==7)]=1.
    # треугольники одного вещества подряд: лишнее (вторая кисть, другая шапка) просто не рисуем
    order=np.argsort(M[F[:,0]],kind='stable');F=F[order];V,part,M,w,ao,F=weld(V,part,M,w,ao,F)
    runs=[];mm=M[F[:,0]];i=0
    while i<len(F):
        j=i
        while j<len(F) and mm[j]==mm[i]:j+=1
        runs.append([int(mm[i]),i*3,(j-i)*3]);i=j
    P=np.round(V*4000).astype(int);assert abs(P).max()<32767
    # разности соседних: байты маленькие, хорошо сжимаются при передаче
    def delta(x):x=np.diff(x,prepend=0);return ((x<<1)^(x>>31)).astype('<u2')
    pos=np.stack([delta(P[:,k]) for k in range(3)]);w2=np.round(np.clip(w,0,2)*127).astype(np.uint8);ao2=np.round(np.clip(ao,0,1)*255).astype(np.uint8)
    f=F.ravel();dl=np.zeros(len(f),int);hi=0
    for q,x in enumerate(f):dl[q]=hi-x;hi=max(hi,x+1) # новая вершина — 0, старые — на сколько назад
    I=dl.astype('<u2');b=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
    lohi=lambda a:np.concatenate([(a&255).astype(np.uint8),(a>>8).astype(np.uint8)])
    J=d['q'];r=lambda v:[round(float(x),4) for x in v]
    m=dict(n=len(V),t=len(F),p=b(np.concatenate([lohi(pos[k]) for k in range(3)])),k=b(np.concatenate([part.astype(np.uint8)*32+M.astype(np.uint8),w2,np.diff(ao2.astype(int),prepend=0).astype(np.uint8)])),i=b(lohi(I)),runs=runs,h=round(float(d['h']),3),hip=r(J['hip_l']),sl=r(J['sh_l']),sr=r(J['sh_r']),el=r(J['el_l']),er=r(J['el_r']),hl=r(J['ha_l']),hr=r(J['ha_r']),neck=r(J['neck']),head=r(J['head']),sp=r(J['sp']),belt=round(float(d['belt'] or 0),4),eye=r(d['eyes'][0]),eyeR=round(float(d['eyeR']),4),mouth=r(d['mouth']),top=round(float(d['k']['top']),4),chin=round(float(d['k']['chin']),4),hc=round(float(d['k']['cz']),4),face=round(float(d['k']['face']),4),rx=round(float(d['k']['rx']),4))
    out[name]=m;s=json.dumps(m);tot+=len(s);print(name,len(V),len(F),'КБ',len(s)//1024,'сжато',len(zlib.compress(s.encode(),9))//1024,'вещества',[x[0] for x in runs],flush=True)
assert max(part.max(),0)<8
json.dump(out,open('kisi.json','w'),separators=(',',':'));print('всего КБ',tot//1024,'сжато',len(zlib.compress(open('kisi.json','rb').read(),9))//1024)
