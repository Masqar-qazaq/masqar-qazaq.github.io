# сетки зверей для сайта: тело, грива с чёлкой, хвост; у верблюда — два горба и шерсть. Всё в метрах, голова к +z
import sys;sys.path[:0]=['/home/claude/mal/py','/home/claude/folk/bpy']
from rig import *
import bpy,bmesh,mathutils
from mathutils.bvhtree import BVHTree
V3=mathutils.Vector
def tree(P,T):return BVHTree.FromPolygons([tuple(p) for p in P],[tuple(int(x) for x in t) for t in T])
def pack(m,mat=0,D=None,flex=None):
    n=len(m['P']);return dict(P=np.array(m['P'],float),UV=np.array(m['UV'],float),T=np.array(m['T'],int),W=list(m['W']),mat=np.full(n,mat),D=np.zeros((n,3)) if D is None else np.array(D,float),ao=np.ones(n),flex=np.zeros(n) if flex is None else np.array(flex,float),rigid=np.zeros(n))
def join(*L):
    o=0;T=[]
    for m in L:T.append(m['T']+o);o+=len(m['P'])
    return dict(P=np.vstack([m['P'] for m in L]),UV=np.vstack([m['UV'] for m in L]),T=np.vstack(T),W=sum([m['W'] for m in L],[]),mat=np.hstack([m['mat'] for m in L]),D=np.vstack([m['D'] for m in L]),ao=np.hstack([m['ao'] for m in L]),flex=np.hstack([m['flex'] for m in L]),rigid=np.hstack([m['rigid'] for m in L]))
def near(body,p,axis=None):
    """веса ближайшей точки тела"""
    d=((body['P']-p)**2).sum(1);return body['W'][int(d.argmin())]
def blendW(body,p,r=.10):
    d=np.sqrt(((body['P']-p)**2).sum(1));o=np.argsort(d)[:10];w={}
    for i in o:
        k=np.exp(-(d[i]/r)**2)+1e-6
        for j,x in body['W'][i]:w[j]=w.get(j,0)+x*k
    w=sorted(w.items(),key=lambda q:-q[1])[:4];t=sum(x for _,x in w);return[(j,x/t) for j,x in w]
def occlude(m,body,ground=True,n=64,reach=1.2,ptex=None):
    """затенение: сколько неба видит точка; своё тело и земля мешают"""
    bt=tree(body['P'],body['T']);rng=np.random.default_rng(3);u=rng.normal(size=(n*4,3));u/=np.linalg.norm(u,axis=1)[:,None];X=m['P']+m['D'];N=normals(X,m['T']);A=np.ones(len(X))
    for i,(p,q) in enumerate(zip(X,N)):
        hit=tot=0
        for d in u:
            c=d@q
            if c<.05:continue
            tot+=c;o=p+q*.012+d*.004
            h=bt.ray_cast(V3(o),V3(d),reach)
            if h[0] is not None:hit+=c*(1-.6*h[3]/reach)
            elif ground and d[1]<-.05:hit+=c*.62
        A[i]=1-hit/max(tot,1e-6)
    return A
def normals(P,T):
    N=np.zeros_like(P);a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]];f=np.cross(b-a,c-a)
    for k in range(3):np.add.at(N,T[:,k],f)
    key={};M=np.zeros_like(N)
    for i,p in enumerate(np.round(P,4)):key.setdefault(tuple(p),[]).append(i)
    for l in key.values():M[l]=N[l].sum(0)
    return M/np.maximum(np.linalg.norm(M,axis=1),1e-9)[:,None]
def outward(m):
    """все треугольники лицом наружу"""
    P,T=m['P'],m['T'];v=np.einsum('ij,ij->i',P[T[:,0]],np.cross(P[T[:,1]],P[T[:,2]])).sum()
    if v<0:m['T']=T[:,::-1].copy()
    return m
def thin(m,ratio):
    """упрощённая сетка для дали: веса и развёртка сохраняются"""
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new('a');key={};vi=[]
    for p in np.round(m['P'],5):vi.append(key.setdefault(tuple(p),len(key)))
    W={}
    for i,v in enumerate(vi):W[v]=m['W'][i]
    me.from_pydata(list(key),[],[[vi[a] for a in t] for t in m['T']]);uv=me.uv_layers.new()
    for f,t in zip(me.polygons,m['T']):
        for l,a in zip(f.loop_indices,t):uv.data[l].uv=m['UV'][a]
    o=bpy.data.objects.new('a',me);bpy.context.scene.collection.objects.link(o)
    for j in range(max(j for w in W.values() for j,_ in w)+1):o.vertex_groups.new(name=str(j))
    for v,w in W.items():
        for j,x in w:o.vertex_groups[j].add([v],x,'REPLACE')
    q=o.modifiers.new('d','DECIMATE');q.ratio=ratio;q.use_collapse_triangulate=True;q.use_symmetry=True;q.symmetry_axis='X'
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();u=e.uv_layers[0].data;K={};P=[];UV=[];Ws=[];T=[]
    for f in e.polygons:
        t=[]
        for l in f.loop_indices:
            v=e.loops[l].vertex_index;a=(v,round(u[l].uv[0],3),round(u[l].uv[1],3))
            if a not in K:
                K[a]=len(P);P.append(tuple(e.vertices[v].co));UV.append(tuple(u[l].uv));w=sorted([(g.group,g.weight) for g in e.vertices[v].groups if g.weight>.004],key=lambda q:-q[1])[:4];s=sum(x for _,x in w) or 1;Ws.append([(j,x/s) for j,x in w])
            t.append(K[a])
        for i in range(1,len(t)-1):T.append([t[0],t[i],t[i+1]])
    return dict(P=np.array(P),UV=np.array(UV),T=np.array(T),W=Ws)
def sheet(rows,cols,f,uv,body,flex=1.,closed=False,w=None):
    """полотно волос: f(s,t) → (корень, отвес, вес-точка)"""
    P=[];D=[];U=[];W=[];F=[];T=[]
    for i in range(cols):
        s=i/(cols-1)
        for j in range(rows):
            t=j/(rows-1);r,d=f(s,t);P.append(r);D.append(d);U.append(uv(s,t));W.append(w(s) if w else blendW(body,np.array(r)));F.append(flex*t)
    for i in range(cols-1):
        for j in range(rows-1):a=i*rows+j;T+=[[a,a+rows,a+1],[a+1,a+rows,a+rows+1]]
    return dict(P=np.array(P),UV=np.array(U),T=np.array(T),W=W,D=np.array(D),flex=np.array(F))
def horse_hair(b,r,cols=13,rows=5,lod=0):
    """грива на обе стороны, чёлка"""
    bt=tree(b['P'],b['T']);C=np.array([[1.868,1.085],[1.85,.97],[1.795,.87],[1.735,.795],[1.675,.725],[1.61,.65],[1.54,.57],[1.465,.47],[1.42,.36],[1.40,.27]]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];d/=d[-1]
    at=lambda s:np.array([np.interp(s,d,C[:,0]),np.interp(s,d,C[:,1])]);out=[];rng=np.random.default_rng(5)
    for side in(1,-1):
        J=rng.random((cols,3))
        def f(s,t,side=side,J=J):
            y,z=at(s);i=round(s*(cols-1));L=(.30+.13*np.sin(np.pi*min(1,.12+s*.95))**.8)*(.90+.2*J[i,0])*(1 if side>0 else .86);root=np.array([side*.004,y+.012,z])
            q=L*t;yy=y-q;hit=bt.ray_cast(V3((side*1.,yy,z)),V3((-side,0,0)),2.);hw=abs(hit[0][0]) if hit[0] is not None else 0
            x=max(hw,.03*min(1,t*4))+.012+.012*np.sin(t*3.1);x=max(x,f.last.get((i,),0) if t>.55 else 0);f.last[(i,)]=x if t<=.55 else max(x,f.last.get((i,),0))
            return root,np.array([side*x if t>0 else side*.004,-q+(.020 if t==0 else .012*(1-t)),(J[i,1]-.5)*.05*t-.02*t])
        f.last={};uv=(lambda s,t:(.03+.70*s,.965-.93*t)) if side>0 else (lambda s,t:(.73-.70*s,.965-.93*t));out.append(pack_sheet(sheet(rows,cols,f,uv,b),1))
    # чёлка между ушами на лоб
    hd=r.id['Horse_Head']
    for k,(x0,L,sl) in enumerate([(-.028,.24,-.03),(.0,.30,.0),(.028,.25,.03)] if not lod else [(0,.27,0)]):
        def g(s,t):
            x=x0+(s-.5)*(.055 if not lod else .10);q=np.array([x,1.872,1.105]);h=L*t;z=1.105+h*.70;yy=1.88-h*.62;hit=bt.ray_cast(V3((x+sl*t,yy+.4,z+.28)),V3((0,-.82,-.573)),1.2);p=np.array(hit[0])+np.array([0,.82,.573])*(.014+.012*np.sin(t*3.1)) if hit[0] is not None else np.array([x,yy,z]);return q,p-q
        out.append(pack_sheet(sheet(4 if not lod else 3,3 if not lod else 2,g,lambda s,t,k=k:(.12+.2*k+.13*s,.95-.90*t),b,w=lambda s:[(hd,1.)]),1,1))
    return out
def pack_sheet(m,mat,rigid=0):
    n=len(m['P']);return dict(rigid=np.full(n,float(rigid)),P=m['P'],UV=m['UV'],T=m['T'],W=m['W'],mat=np.full(n,mat),D=m['D'],ao=np.ones(n),flex=m['flex'])
def horse(lod=0):
    r=pony();b=outward(pack(r.soup()[0]));body=b
    # морда крупнее, шея и грудь толще, ноги короче и крепче — степная лошадь
    if lod:t=thin(b,.235);b=outward(pack(t))
    t=r.soup('meshes/props/horse/pony_hair_tail_01.dae')[0];tl=pack(t,2);c=tl['P'];z0=-.66;k=np.clip((1.40-c[:,1])/.5,0,1);c[:,0]*=1+.9*k;c[:,2]=c[:,2]-.02*k;tl['flex']=np.clip((1.35-c[:,1])/1.2,0,1)
    if lod:tl=pack(thin(t,.30),2);tl['P'][:,0]*=1.7;tl['flex']=np.clip((1.35-tl['P'][:,1])/1.2,0,1)
    b['ao']=occlude(b,body);H=horse_hair(body,r,*( (13,5,0) if not lod else (6,3,1)));m=join(b,*H,tl);return r,m
def split(m,f):
    """мельче сетка там, где f(середина) — истина: каждый такой треугольник на четыре, соседям добавляем недостающие точки"""
    P,UV,W=list(m['P']),list(m['UV']),list(m['W']);T=[list(t) for t in m['T']];key={};pos={}
    for i,p in enumerate(P):pos.setdefault(tuple(np.round(p,4)),[]).append(i)
    pk=lambda i:tuple(np.round(m['P'][i],4)) if i<len(m['P']) else tuple(np.round(P[i],4));mark=[f((P[t[0]]+P[t[1]]+P[t[2]])/3) for t in T];cut=set()
    for t,k in zip(T,mark):
        if k:
            for a,b in((0,1),(1,2),(2,0)):cut.add(frozenset((pk(t[a]),pk(t[b]))))
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in key:
            key[k]=len(P);P.append((P[a]+P[b])/2);UV.append((UV[a]+UV[b])/2);w={}
            for j,x in list(W[a])+list(W[b]):w[j]=w.get(j,0)+x/2
            w=sorted(w.items(),key=lambda q:-q[1])[:4];s_=sum(x for _,x in w);W.append([(j,x/s_) for j,x in w])
        return key[k]
    O=[]
    for t in T:
        c=[frozenset((pk(t[a]),pk(t[(a+1)%3]))) in cut and pk(t[a])!=pk(t[(a+1)%3]) for a in range(3)];n=sum(c)
        if n==0:O.append(t);continue
        a,b,d=t
        if n==3:x,y,z=mid(a,b),mid(b,d),mid(d,a);O+=[[a,x,z],[x,b,y],[z,y,d],[x,y,z]]
        elif n==1:
            k=c.index(True);a,b,d=t[k],t[(k+1)%3],t[(k+2)%3];x=mid(a,b);O+=[[a,x,d],[x,b,d]]
        else:
            k=c.index(False);a,b,d=t[k],t[(k+1)%3],t[(k+2)%3];y,z=mid(b,d),mid(d,a);O+=[[a,b,y],[a,y,z],[z,y,d]] # ребро ab целое
    return dict(P=np.array(P),UV=np.array(UV),T=np.array(O),W=W)
HUMP=[(.23,.47,.150),(-.43,.45,.158)] # горбы айыр түйе: где, высота над спиной, ширина
def two_humps(m):
    """один горб → два: спину кладём ровно и поднимаем два горба"""
    P=m['P'];top=np.array([[-.86,1.34],[-.83,1.43],[-.80,1.51],[-.75,1.55],[-.65,1.61],[-.56,1.67],[-.41,1.74],[-.32,1.83],[-.25,1.87],[-.10,1.92],[.03,1.90],[.10,1.86],[.23,1.79],[.31,1.77],[.45,1.73],[.53,1.70],[.60,1.64],[.71,1.55]]);base=np.array([[-.86,1.34],[-.80,1.50],[-.65,1.57],[-.45,1.585],[-.1,1.56],[.2,1.60],[.45,1.63],[.60,1.62],[.71,1.55]])
    for p in P:
        x,y,z=p
        if not(-.86<z<.71) or y<1.25:continue
        yt=np.interp(z,top[:,0],top[:,1]);yb=np.interp(z,base[:,0],base[:,1]);k=np.clip((y-1.25)/(yt-1.25),0,1.05);y0=1.25+k*(yb-1.25);h=0
        for zc,H,w in HUMP:
            d=abs(z-zc)/w;g=np.exp(-(d**2.4)*.62);r=abs(x)/(.225*(.60+.40*g));q=H*g*max(0,1-r**2)**.80*np.clip((k-.40)/.5,0,1)
            if q>h:h=q;ln=(.075 if zc>0 else -.09)*(q/H)**2 # горбы чуть завалены в стороны, как у живых
        p[1]=y0+h;p[0]=x*(1+.10*np.clip((k-.3),0,1)*(1-h/.5))+(ln if h>0 else 0)
    return m
def camel_wool(b,r,lod=0):
    bt=tree(b['P'],b['T']);rng=np.random.default_rng(9);out=[];uv=lambda u0:(lambda s,t:(u0+.30*s,.96-.90*t));N=r.id
    up=lambda x,z:bt.ray_cast(V3((x,3.,z)),V3((0,-1,0)),3.)[0];dn=lambda x,z,y0=.6:bt.ray_cast(V3((x,y0,z)),V3((0,1,0)),3.)[0];K='Camelus_'
    # шерсть на горбах свисает на обе стороны
    for zc,H,w in HUMP:
        for side in(1,-1):
            def f(s,t,zc=zc,w=w,side=side):
                z=zc+(s-.5)*w*2.3;c=up(.004*side,z);c=np.array(c);L=.24+.10*np.sin(np.pi*s);y=c[1]-L*t;h=bt.ray_cast(V3((side*1.,y,z)),V3((-side,0,0)),1.4)[0];x=abs(h[0]) if h is not None else 0;return c+np.array([0,.012,0]),np.array([side*(max(x,.03*t)+.018*min(1,t*3)),-L*t+.02*(t==0),(s-.5)*.05*t])
            out.append(pack_sheet(sheet(4 if not lod else 2,6 if not lod else 3,f,uv(.03+.33*(side>0)),b,.7),1))
    # ось шеи: от неё ищем хребет и низ
    ax=np.array([[1.36,.62],[1.37,.74],[1.40,.92],[1.45,1.03],[1.60,1.14],[1.78,1.165],[1.93,1.17]]);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(ax,axis=0),axis=1))];d/=d[-1]
    def rib(s,up_):
        c=np.array([0,np.interp(s,d,ax[:,0]),np.interp(s,d,ax[:,1])]);e=.04;q=np.array([np.interp(min(1,s+e),d,ax[:,k])-np.interp(max(0,s-e),d,ax[:,k]) for k in(0,1)]);q/=np.linalg.norm(q);n=np.array([0,q[1],-q[0]])*(1 if up_ else -1);h=bt.ray_cast(V3(c),V3(n),.6)[0];return(np.array(h) if h is not None else c+n*.12),n
    # борода: от горла до груди по низу шеи
    for dx,u0 in((.030,.05),(-.030,.38),(0,.2)) if not lod else((0,.2),):
        J=rng.random(12)
        def g(s,t,dx=dx,J=J):
            c,n=rib(.10+.86*s,False);L=(.13+.17*np.sin(np.pi*min(1,.1+.9*s))**.8)*(.85+.3*J[int(s*9)]);return c-n*.045+np.array([dx,0,0]),np.array([dx*(.4+.7*t),-L*t,.0])+n*(.045*min(1,3*t)+.006*t)
        out.append(pack_sheet(sheet(4 if not lod else 2,10 if not lod else 4,g,uv(u0),b,1.),1))
    # загривок
    for side in(1,-1):
        def q(s,t,side=side):
            c,n=rib(.06+.86*s,True);L=.10+.05*np.sin(np.pi*s);dn_=np.array([0,-1.,0])*(1-abs(n[2]))+(-n)*abs(n[2]);p=c+dn_*L*t;h=bt.ray_cast(V3(p+np.array([side*.6,0,0])),V3((-side,0,0)),1.)[0];x=abs(h[0]) if h is not None and t>0 else 0;return c+n*.004,np.array([side*(x+.014*min(1,3*t)),0,0])+dn_*L*t+n*.022*np.sin(3.14*t)
        out.append(pack_sheet(sheet(4 if not lod else 2,9 if not lod else 4,q,uv(.36 if side>0 else .04),b,.6),1,.8))
    # чуб на темени
    hd=N[K+'Head'];tp=np.array(up(0,1.20))
    for a in((0,1.05,2.1,3.14,4.2,5.25) if not lod else (0,3.14)):
        def c_(s,t,a=a):
            b_=a+(s-.5)*1.2;r_=.02+.085*np.sin(min(1.57,t*1.7));return tp+np.array([.012*np.sin(a),-.012,.012*np.cos(a)]),np.array([np.sin(b_)*r_,.055*np.sin(t*2.6)-.13*t*t,np.cos(b_)*r_])
        out.append(pack_sheet(sheet(4 if not lod else 2,3 if not lod else 2,c_,uv(.1+.1*(a%3)),b,.4,w=lambda s:[(hd,1.)]),1,1))
    # «рукава» на плечах передних ног
    for side,n in((1,'L'),(-1,'R')):
        pv=r.pivot[N[K+'Arm_'+n]];wt=[(N[K+'Arm_'+n],1.)]
        for y0,L in((1.14,.20),(1.04,.19),(.93,.17)) if not lod else((1.08,.28),):
            def a_(s,t,y0=y0,L=L,pv=pv):
                th=s*6.28318;o=np.array([pv[0],y0,.41]);di=np.array([np.sin(th),0,np.cos(th)]);h=bt.ray_cast(V3(o+di*.6),V3(-di),.7)[0];R=np.linalg.norm(np.array(h)-o) if h is not None else .09;R=min(R,.125);return o+di*(R*.90),np.array([di[0]*(.05*np.sin(2.4*t)),-L*t,di[2]*(.05*np.sin(2.4*t))])
            out.append(pack_sheet(sheet(3 if not lod else 2,9 if not lod else 5,a_,uv(.06+.3*(y0>1)),b,.5,w=lambda s:wt),1,1.))
    return out
def camel_(lod=0):
    r=camel();b=r.soup()[0];b['P'][:,0]*=1.06
    back=lambda c:c[1]>1.38 and -.80<c[2]<.62 and abs(c[0])<.30
    b=split(b,back);b=split(b,lambda c:c[1]>1.52 and -.74<c[2]<.52 and abs(c[0])<.22);b=two_humps(b);b=outward(pack(thin(b,.52)));body=b
    if lod:b=outward(pack(thin(b,.24)))
    b['ao']=occlude(b,b);return r,join(b,*camel_wool(body,r,lod))
if __name__=='__main__':
    for l in(0,1):
        r,m=camel_(l);print('верблюд',l,'точек',len(m['P']),'треугольников',len(m['T']),'материалы',np.bincount(m['mat']))
        r,m=horse(l);print('лошадь',l,'точек',len(m['P']),'треугольников',len(m['T']),'материалы',np.bincount(m['mat']),'затенение',m['ao'][m['mat']==0].min().round(2),m['ao'][m['mat']==0].max().round(2))
