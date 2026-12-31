# ер-тұрман: көрпе под седлом, ер с высокой лукой, тебінгі, стремена, подпруга, нагрудник, подхвостник, уздечка.
# Ткань и ремни ложатся по телу лошади (лучами на поверхность), седло твёрдое — у всех его точек вес одной и той же точки спины
from geo import *
CLOTH,LEATH,SILV,PAD=3,4,5,6
def er(body,r,lod=0):
    bt=tree(body['P'],body['T']);out=[]
    ray=lambda o,d,l=3.:(lambda h:(np.array(h[0]),np.array(h[1])) if h[0] is not None else (None,None))(bt.ray_cast(V3(o),V3(d),l))
    def ring(c,d,far=1.3): # точка тела, если смотреть снаружи на c вдоль −d
        c=np.array(c,float);d=np.array(d,float);d/=np.linalg.norm(d);p,n=ray(c+d*far,-d,far)
        if p is None:return c+d*.05,d
        return p,(n if n@d>0 else -n)
    top=lambda x,z:ring((x,.6,z),(0,1,0),1.6)[0][1]
    def grid(P,U,rows,cols,mat,W=None,closed=False):
        T=[]
        for i in range(cols-(0 if closed else 1)):
            for j in range(rows-1):a=i*rows+j;b=((i+1)%cols)*rows+j;T+=[[a,b,a+1],[a+1,b,b+1]]
        n=len(P);P=np.array(P,float);out.append(dict(P=P,UV=np.clip(np.array(U,float),0,1),T=np.array(T),W=[W]*n if W else [blendW(body,p,.12) for p in P],mat=np.full(n,mat),D=np.zeros((n,3)),ao=np.ones(n),flex=np.zeros(n),rigid=np.zeros(n)))
    SEAT=blendW(body,np.array([0,top(0,-.03),-.03]),.16) # за эту точку спины держатся седло, стремена и всадник
    # көрпе (тоқым) по спине и бокам
    nz,na=(11,17) if not lod else(4,7);zs=np.linspace(-.47,.31,nz);P=[];U=[]
    for i,z in enumerate(zs):
        e=abs(2*i/(nz-1)-1);A=np.radians(104-9*e**4)
        for j in range(na):
            t=2*j/(na-1)-1;a=A*t;p,n=ring((0,1.02,z),(np.sin(a),np.cos(a),0));p=p+n*(.020 if not lod else .035);P.append(p);U.append((i/(nz-1),j/(na-1)))
    grid(P,U,na,nz,CLOTH)
    # ер: дуга спереди высокая и узкая, сзади низкая и широкая
    S=[(.235,.052,.235,1.7),(.215,.090,.215,1.9),(.170,.135,.125,2.0),(.10,.155,.062,2.1),(.0,.172,.045,2.1),(-.11,.190,.055,2.1),(-.19,.205,.092,2.1),(-.245,.212,.150,2.0),(-.275,.205,.150,2.0)] if not lod else [(.22,.075,.21,1.8),(.10,.15,.06,2.1),(-.11,.19,.055,2.1),(-.265,.21,.15,2.0)]
    m=9 if not lod else 5;P=[];U=[]
    for k,(z,w,h,q) in enumerate(S):
        y0=top(0,min(z,.20));
        for j in range(m):
            t=2*j/(m-1)-1;x=w*t;ys=ring((x,.6,min(z,.2)),(0,1,0),1.6)[0][1]+.018;y=y0+h+.020-(h-.004+max(0,y0-ys+.02))*abs(t)**q;P.append((x,max(y,ys-.01),z-(.05*(1-abs(t)) if k<2 and not lod else 0)*-1));U.append((k/(len(S)-1),j/(m-1)))
    grid(P,U,m,len(S),LEATH,SEAT)
    # торцы луки спереди и сзади
    for k,dz in((0,1),(len(S)-1,-1)):
        a=[P[k*m+j] for j in range(m)];z=S[k][0];Q=[];V_=[]
        for j,p in enumerate(a):Q+=[p,(p[0],ring((p[0],.6,min(z,.2)),(0,1,0),1.6)[0][1]+.012,p[2])];V_+=[(.2,j/(m-1)),(.8,j/(m-1))]
        grid(Q,V_,2,m,LEATH,SEAT)
    # серебро по краю луки
    if not lod:
        for k in(1,7):
            z,w,h,q=S[k];Q=[];V_=[]
            for j in range(11):
                t=2*j/10-1;x=w*t;y0=top(0,min(z,.2));ys=ring((x,.6,min(z,.2)),(0,1,0),1.6)[0][1]+.018;y=max(y0+h+.020-(h-.004+max(0,y0-ys+.02))*abs(t)**q,ys)+.006;o=.05*(1-abs(t)) if k<2 else 0
                Q+=[(x*1.03,y,z+o-.014),(x*1.03,y,z+o+.014)];V_+=[(0,j/10),(1,j/10)]
            grid(Q,V_,2,11,SILV,SEAT)
    # көрпеше — подушка на седле
    zz=(.09,.02,-.07,-.16,-.20) if not lod else(.08,-.18);mm=7 if not lod else 3;P=[];U=[]
    for i,z in enumerate(zz):
        w,h,q=[np.interp(z,[s[0] for s in S][::-1],[s[k] for s in S][::-1]) for k in(1,2,3)];y0=top(0,z)
        for j in range(mm):
            t=2*j/(mm-1)-1;x=w*1.02*t;ys=ring((x,.6,z),(0,1,0),1.6)[0][1]+.018;y=y0+h+.020-(h-.004+max(0,y0-ys+.02))*abs(t)**q+.022*(1-.5*abs(t)**6)*(1 if 0<i<len(zz)-1 or lod else .35);P.append((x,y,z));U.append((i/(len(zz)-1),j/(mm-1)))
    grid(P,U,mm,len(zz),PAD,SEAT)
    # тебінгі — кожаные крылья по бокам
    for s in(1,-1):
        P=[];U=[];nr,nc=(5,4) if not lod else(3,2)
        for i in range(nc):
            for j in range(nr):
                t=j/(nr-1);z=(-.13+.30*i/(nc-1))*(1-.12*t)+.02;y=1.315-.455*t-(.05*np.sin(np.pi*i/(nc-1)) if j==nr-1 and not lod else 0);p,n=ring((0,y,z),(s,0,0));P.append(p+n*.027);U.append((i/(nc-1),t))
        grid(P,U,nr,nc,LEATH,SEAT)
    # стремя: ремень и дужка
    for s in(1,-1):
        x1=abs(ring((0,1.0,.06),(s,0,0))[0][0])+.105;y0,y1=1.16,.825
        if not lod:
            grid([(s*(abs(ring((0,y,.06),(s,0,0))[0][0])+o),y,z) for y,o in((1.18,.036),(1.08,.050),(1.0,.085)) for z in(.045,.075)]+[(s*(x1+.02),y1+.105,.047),(s*(x1+.02),y1+.105,.073)],[(j,i/3) for i in range(4) for j in(0,1)],2,4,LEATH,SEAT)
            P=[];U=[];K=[(-.0,.105),(-.045,.085),(-.062,.045),(-.058,.0),(.058,.0),(.062,.045),(.045,.085),(.0,.105)]
            for i,(dz,dy) in enumerate(K):
                w=.012 if 2<i<5 else .010;wx=.050 if 2<i<5 else .012
                for q in((-wx,0),(wx,0)):P.append((s*(x1+.02)+q[0],y1+dy,.060+dz));U.append((q[0]>0,i/7))
            grid(P,U,2,8,SILV,SEAT);out[-1]['T']=np.vstack([out[-1]['T'],out[-1]['T']])
    if not lod:
        band=lambda pts,mat,W=None:grid([q for p in pts for q in p],[(j,i/(len(pts)-1)) for i in range(len(pts)) for j in(0,1)],2,len(pts),mat,W)
        def along(fn,n,w,off,mat,ax): # ремень: fn(t) → (центр, наружу), ширина вдоль ax
            pts=[]
            for i in range(n):
                c,d=fn(i/(n-1));a=np.array(ax,float);p1,n1=ring(np.array(c)-a*w/2,d);p2,n2=ring(np.array(c)+a*w/2,d);pts.append((p1+n1*off,p2+n2*off))
            band(pts,mat)
        along(lambda t:((0,.95,.17),(np.sin(np.pi*(2*t-1)),np.cos(np.pi*(2*t-1)),0)),27,.075,.013,LEATH,(0,0,1)) # тартпа, подпруга
        along(lambda t:((0,1.13-.17*np.cos(np.pi*(t-.5)),.30),(np.sin(np.pi*(t-.5)*1.02),0,np.cos(np.pi*(t-.5)*1.02))),19,.034,.014,LEATH,(0,1,0)) # өмілдірік
        along(lambda t:((0,1.13-.17*np.cos(np.pi*(t-.5)),.30),(np.sin(np.pi*(t-.5)*.94),0,np.cos(np.pi*(t-.5)*.94))),19,.010,.017,SILV,(0,1,0))
        along(lambda t:((0,.9,-.27-.37*t),(0,1,0)),7,.030,.012,LEATH,(1,0,0)) # құйысқан
        # уздечка: ось головы от затылка к губам
        hd=r.id['Horse_Head'];hw=np.array([sum(x for j,x in w if j==hd) for w in body['W']]);H=body['P'][hw>.6];a0=np.array([0,1.80,1.045]);tip=H[(H@np.array([0,-.55,.83])).argmax()]*[0,1,1];ax=tip-a0;L=np.linalg.norm(ax);ax/=L;up=np.cross(ax,[1,0,0]);up*=np.sign(up@np.array([0,.6,.8]));WH=[(hd,1.)];mid=lambda t:a0+ax*L*t-up*np.interp(t,[0,.3,1],[.06,.055,.035])
        def loop(t,w,lean=0.,n=17,off=.010,mat=LEATH,a=(0,1)):
            pts=[]
            for i in range(n):
                f=2*np.pi*(a[0]+(a[1]-a[0])*i/(n-1));d=np.array([np.sin(f),0,0])+up*np.cos(f);c=mid(t)+ax*lean*np.cos(f);p1,n1=ring(c-ax*w/2,d,.5);p2,n2=ring(c+ax*w/2,d,.5);pts.append((p1+n1*off,p2+n2*off))
            band(pts,mat,WH)
        loop(.62,.024);loop(.20,.022,0,11,.012,LEATH,(-.27,.27));loop(.055,.022,-.02,9,.02,LEATH,(-.24,.24))
        BIT=[]
        for s in(1,-1):
            pts=[]
            for i in range(8):
                t=.07+(.80-.07)*i/7;p1,n1=ring(mid(t)-up*.013+up*.010,(s,0,0),.5);p2,n2=ring(mid(t)-up*.013-up*.012,(s,0,0),.5);pts.append((p1+np.array([s*.010,0,0]),p2+np.array([s*.010,0,0])))
            band(pts,LEATH,WH);b=pts[-1][0]*.5+pts[-1][1]*.5;BIT.append(b+np.array([s*.006,0,0]));Q=[b+np.array([s*.008,0,0])+ax*.026*np.cos(f)+up*.026*np.sin(f) for f in np.linspace(0,2*np.pi,8)];q2=[b+np.array([s*.010,0,0])+ax*.016*np.cos(f)+up*.016*np.sin(f) for f in np.linspace(0,2*np.pi,8)];band(list(zip(Q,q2)),SILV,WH)
        er.bit=BIT
    x1=abs(ring((0,1.0,.06),(1,0,0))[0][0])+.105;er.stir=[x1+.02,.825,.060];er.seat=[0.,top(0,-.07)+.095,-.07];er.w=SEAT;m=join(*out);return m
if __name__=='__main__':
    r,m=horse(0);b=dict(P=m['P'][m['mat']==0],T=None);r_,B=pony(),None
    from bl import scene,shot,cam;import bpy
    full=outward(pack(r_.soup()[0]));e=er(full,r_);print('ер',len(e['P']),len(e['T']),'стремя',er.stir,'седло',er.seat,'удила',er.bit,'вес',er.w)
    def put(P,T,col,name):
        me=bpy.data.meshes.new(name);me.from_pydata([(p[0],-p[2],p[1]) for p in P],[],[tuple(int(x) for x in t) for t in T]);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);a=bpy.data.materials.new(name);a.use_nodes=True;a.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*col,1);me.materials.append(a)
    for i,(ey,lens) in enumerate((((3.2,1.6,1.9),50),((-2.6,1.7,-2.4),50),((1.6,1.9,2.6),75))):
        scene(900,700,24);put(full['P'],full['T'],(.35,.2,.12),'b')
        for k,c in((3,(.5,.05,.05)),(4,(.12,.06,.03)),(5,(.7,.7,.68)),(6,(.1,.15,.45))):
            T=e['T'][e['mat'][e['T'][:,0]]==k]
            if len(T):put(e['P'],T,c,str(k))
        cam((ey[0],-ey[2],ey[1]),(0,0 if i<2 else -.55,1.1 if i<2 else 1.4),lens);shot(f'/home/claude/mal/pre/er_{i}.png')
