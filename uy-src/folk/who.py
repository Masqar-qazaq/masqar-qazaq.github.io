from make_folk import *
def arms(L,R_):
    def f(V):
        q=joints(V);R={}
        for k,(u,w) in(('l',L),('r',R_)):
            Ru=between(q['el_'+k]-q['sh_'+k],np.array(u,float));Rf=between(Ru@(q['ha_'+k]-q['el_'+k]),np.array(w,float));R['uarm_'+k]=(Ru,q['sh_'+k],None);R['larm_'+k]=(Ru.T@Rf@Ru,q['el_'+k],'uarm_'+k)
        return lbs(V,q,R)
    return f
def cuffs(s,mat=1,r=.052,wide=.034):
    for k,p in(('l',2),('r',3)):
        el,ha=s.q['el_'+k],s.q['ha_'+k];d=(ha-el);L=np.linalg.norm(d);d/=L;c=el+d*L*.93;v,f=rod(c-d*wide*.6,c+d*wide*.6,r,r*1.04,8);s.put(v,f,p,mat,np.ones(len(v)))
    return s
def tuck(s,H): # что под платком — прижимаем, чтобы не торчало сквозь него
    for i,(v,f,p,m,w) in enumerate(s.P):
        if p[0] in(0,2,3) and m[0]==0:
            k=np.clip((v[:,1]-H)/.05,0,1);v[:,0]*=1-.13*k;v[:,2]=v[:,2]*(1-.20*k)-.004*k;v[:,1]-=.016*k
    return s
def skull(s):
    lo,hi=s.box();V=s.V[[k for k in ids('body') if WM[k,1]>.9]];chin=V[V[:,2]>hi[2]-.035][:,1].min();up=V[V[:,1]>hi[1]-.45*(hi[1]-chin)];return dict(top=hi[1],chin=chin,hh=hi[1]-chin,rx=(up[:,0].max()-up[:,0].min())/2,rz=(up[:,2].max()-up[:,2].min())/2,cz=(up[:,2].max()+up[:,2].min())/2,face=hi[2])
def fur_hat(s,flaps=True,dome=1,tall=.05,fur=3):
    k=skull(s);b=k['top']-.40*k['hh'];h=k['hh'];x,z,c=k['rx'],k['rz'],k['cz']
    s.put(*rings([(b-.01*h,x*1.03,z*1.02,0,c),(b,x*1.24,z*1.17,0,c),(b+.10*h,x*1.36,z*1.27,0,c),(b+.22*h,x*1.34,z*1.24,0,c),(b+.30*h,x*1.16,z*1.10,0,c)],12),1,fur)
    s.put(*rings([(b+.22*h,x*1.18,z*1.12,0,c),(b+.36*h,x*1.10,z*1.05,0,c),(k['top']+tall*.45,x*.78,z*.76,0,c-.004),(k['top']+tall,x*.22,z*.22,0,c-.006)],10),1,dome)
    if flaps:
        a=np.radians(62);v,f=rings([(b-.66*h,x*1.02,z*1.30,0,c-.020),(b-.52*h,x*1.24,z*1.36,0,c-.014),(b-.30*h,x*1.30,z*1.28,0,c-.006),(b+.05*h,x*1.24,z*1.17,0,c)],9,False,a,2*np.pi-a);s.put(v,f,1,fur)
    return s
def felt_hat(s):
    k=skull(s);b=k['top']-.36*k['hh'];h=k['hh'];x,z,c=k['rx'],k['rz'],k['cz']
    s.put(*rings([(b-.02*h,x*1.06,z*1.04,0,c),(b-.03*h,x*1.42,z*1.36,0,c),(b+.13*h,x*1.46,z*1.40,0,c),(b+.14*h,x*1.16,z*1.12,0,c),(b+.42*h,x*.98,z*.95,0,c),(k['top']+.10*h,x*.66,z*.64,0,c),(k['top']+.27*h,x*.10,z*.10,0,c)],12),1,4);return s
def cap(s,mat=8,feather=False):
    k=skull(s);b=k['top']-.30*k['hh'];h=k['hh'];x,z,c=k['rx'],k['rz'],k['cz']
    s.put(*rings([(b,x*1.07,z*1.05,0,c),(b+.16*h,x*1.06,z*1.03,0,c),(k['top']+.03*h,x*.80,z*.78,0,c),(k['top']+.06*h,x*.2,z*.2,0,c)],12),1,mat)
    if feather:
        for i in(-1,0,1):s.put(*rod((i*.012,k['top']+.03*h,c),(i*.045,k['top']+.62*h,c-.02),.010,.026,4),1,4)
    return s
def scarf(s,down=.70):
    # кимешек: белый платок закрывает голову, плечи и грудь, лицо открыто; сверху намотан тюрбан
    k=skull(s);h=k['hh'];x,z,c=k['rx'],k['rz'],k['cz'];H=s.h;n=20;ny=s.q['neck'][1];sh=s.q['sh_l'];br=k['top']-.40*h
    L=[(H*down,.215*H/1.6,.195*H/1.6,0,.022),(H*(down+.05),.236*H/1.6,.196*H/1.6,0,.016),(sh[1]-.035,abs(sh[0])+.092,.176*H/1.6,0,.002),(sh[1]+.026,abs(sh[0])+.062,.150*H/1.6,0,-.010),(sh[1]+.070,abs(sh[0])*.90,.122*H/1.6,0,-.010),(ny+.016,x*1.24,z*1.06,0,c-.012),(k['chin']+.02*h,x*1.14,z*1.03,0,c-.004),(k['chin']+.30*h,x*1.15,z*1.05,0,c),(br,x*1.13,z*1.07,0,c),(k['top']-.12*h,x*1.02,z*.98,0,c),(k['top']+.03*h,x*.5,z*.5,0,c)]
    v,f=rings(L,n);keep=[]
    for q in f:
        m=v[q].mean(0);t=np.arctan2(m[0],m[2]-c)
        if abs(t)<np.radians(47) and k['chin']-.02*h<m[1]<br+.02*h:continue
        keep.append(q)
    part=np.where(v[:,1]>ny-.01,1,0)
    s.P.append((v,keep,part,np.full(len(v),4),np.zeros(len(v))))
    s.put(*rings([(br-.03*h,x*1.10,z*1.06,0,c),(br+.02*h,x*1.38,z*1.30,0,c),(br+.18*h,x*1.46,z*1.36,0,c),(br+.36*h,x*1.36,z*1.27,0,c),(br+.44*h,x*1.05,z*1.0,0,c),(k['top']+.09*h,x*.4,z*.4,0,c)],14),1,4);return s
def beard(s,mat=9,long=1.0):
    k=skull(s);h=k['hh'];x,c=k['rx'],k['cz'];f=k['face'];y=k['chin']
    v,g=rings([(y-.52*h*long,.006,.006,0,f-.012),(y-.34*h*long,x*.36,.026,0,f-.018),(y-.10*h,x*.62,.040,0,f-.036),(y+.10*h,x*.80,.046,0,f-.048),(y+.24*h,x*.90,.030,0,f-.056)],9);s.put(v,g,1,mat);return s
def helmet(s):
    k=skull(s);b=k['top']-.42*k['hh'];h=k['hh'];x,z,c=k['rx'],k['rz'],k['cz'];t=k['top']
    s.put(*rings([(b-.01*h,x*1.10,z*1.08,0,c),(b,x*1.20,z*1.16,0,c),(b+.12*h,x*1.20,z*1.16,0,c)],14,False),1,8)
    s.put(*rings([(b+.08*h,x*1.17,z*1.13,0,c),(b+.30*h,x*1.10,z*1.07,0,c),(t+.06*h,x*.80,z*.78,0,c),(t+.26*h,x*.34,z*.33,0,c),(t+.46*h,x*.10,z*.10,0,c),(t+.74*h,.004,.004,0,c)],14),1,5)
    a=np.radians(48);s.put(*rings([(s.q['sh_l'][1]+.004,x*1.95,z*1.45,0,c-.03),(s.q['neck'][1]+.02,x*1.40,z*1.24,0,c-.014),(b-.10*h,x*1.24,z*1.20,0,c-.004),(b+.06*h,x*1.18,z*1.14,0,c)],12,False,a,2*np.pi-a),1,5)
    s.put(*rings([(t+.42*h,x*.10,x*.10,0,c),(t+.50*h,x*.30,x*.30,0,c-.005),(t+.36*h,x*.44,x*.44,0,c-.02),(t+.22*h,x*.40,x*.36,0,c-.03)],8,False),1,8);return s
def disc(c,n,r,dome,seg=16):
    n=np.array(n,float);n/=np.linalg.norm(n);x=np.cross([0,1.,0],n);x/=np.linalg.norm(x);y=np.cross(n,x);V=[np.array(c)+n*dome];F=[]
    for q,(rr,d) in enumerate([(.24,.93),(.86,.36),(1,.0)]):
        for i in range(seg):t=2*np.pi*i/seg;V.append(np.array(c)+(x*np.sin(t)+y*np.cos(t))*r*rr+n*dome*d)
    for i in range(seg):
        j=(i+1)%seg;F.append([0,1+i,1+j])
        for q in range(2):a=1+q*seg;b=a+seg;F.append([a+i,b+i,b+j,a+j])
    return np.array(V),F
YM=[('asian-male-young',1),('universal-male-young-averagemuscle-averageweight',1)];OM=[('asian-male-old',1),('universal-male-old-averagemuscle-averageweight',1)];YF=[('asian-female-young',1),('universal-female-young-averagemuscle-averageweight',1)];OF=[('asian-female-old',1),('universal-female-old-averagemuscle-averageweight',1)]
def kid(g,k=.62):return[(f'asian-{g}-child',k),(f'universal-{g}-child-averagemuscle-averageweight',k),(f'asian-{g}-baby',1-k),(f'universal-{g}-baby-averagemuscle-averageweight',1-k)]
def man():
    s=Man(YM,1.72);s.robe(.34,.14,.026,460,seed=2).sleeves(.020,.030,90).hands().legs().head(320);cuffs(s,3,.056,.040);return fur_hat(s,True)
def elder():
    s=Man(OM,1.66,arms=arms(((.16,-1,.06),(.02,-.96,.26)),((-.22,-.94,.20),(-.05,-.42,.90))));s.robe(.22,.17,.034,460,seed=4).sleeves(.024,.036,90).hands(curl=(.75,1.9)).legs().head(320);beard(s);felt_hat(s);cuffs(s,1,.060,.030)
    h=s.q['ha_r'];s.put(*rod((h[0]-.012,0,h[2]+.075),(h[0]-.012,h[1]+.24,h[2]+.075),.013,.017,6),3,7,np.ones(12));return s
def woman():
    s=Man(YF,1.60,spread=.12,elbow=.36);s.robe(.05,.34,.016,480,fold=.05,seed=1).sleeves(.018,.040,84).hands().legs(top=.2).head(320);cuffs(s,1,.058,.036);tuck(s,H=1.60*.725);return scarf(s)
def boy():
    s=Man(kid('male'),1.12,spread=.14,elbow=.5,legs=.07);s.robe(.33,.20,.018,320,seed=3).sleeves(.014,.022,64).hands(36).legs(.010,64,top=.90).head(280);k=skull(s)
    s.put(*rings([(k['top']-.12*k['hh'],k['rx']*.30,k['rz']*.20,0,k['cz']+k['rz']*.72),(k['top']-.02*k['hh'],k['rx']*.34,k['rz']*.26,0,k['cz']+k['rz']*.66),(k['top']+.045*k['hh'],k['rx']*.14,k['rz']*.12,0,k['cz']+k['rz']*.60)],7),1,3);return fur_hat(s,True,13,.035,12)
def girl():
    s=Man(kid('female'),1.10,spread=.16,elbow=.5,legs=.065);s.robe(.10,.40,.014,340,fold=.055,seed=5).sleeves(.013,.026,64).hands(36).legs(.010,50,top=.2).head(280);k=skull(s);cap(s,8,True)
    s.put(*rings([(k['chin']+.10*k['hh'],k['rx']*1.02,k['rz']*.92,0,k['cz']-.10*k['rz']),(k['top']-.40*k['hh'],k['rx']*1.08,k['rz']*1.02,0,k['cz']-.05*k['rz']),(k['top']-.22*k['hh'],k['rx']*1.05,k['rz']*1.03,0,k['cz'])],10,False,np.radians(58),2*np.pi-np.radians(58)),1,3)
    for sg in(-1,1):s.put(*rod((sg*k['rx']*.98,k['chin']+.16*k['hh'],k['cz']+.01),(sg*.075,s.h*.60,k['cz']+.075),.015,.009,5),1,3)
    b=k['top']-.32*k['hh'];x,z,c,h=k['rx'],k['rz'],k['cz'],k['hh'];s.put(*rings([(b-.02*h,x*1.06,z*1.04,0,c),(b,x*1.28,z*1.22,0,c),(b+.11*h,x*1.38,z*1.30,0,c),(b+.21*h,x*1.28,z*1.22,0,c),(b+.25*h,x*1.05,z*1.02,0,c)],12),1,12)
    return s
def batyr():
    s=Man([(a,1) for a,_ in[('asian-male-young',1),('universal-male-young-maxmuscle-averageweight',1)]],1.80,legs=.13,arms=arms(((.46,-.86,.22),(-.84,.10,.53)),((-.34,-.92,.06),(-.10,.22,.95))))
    s.robe(.52,.16,.034,480,mat=5,fold=.012,seed=2).sleeves(.024,.018,90,mat=5,upto=.86).hands(curl=(2.2,1.9)).legs(.018,78,top=.82).head(320);helmet(s)
    q=s.q
    for k,p in(('l',2),('r',3)): # наплечники
        c=q['sh_'+k];sg=1 if k=='l' else -1;s.put(*disc((c[0]+sg*.040,c[1]+.012,c[2]),(sg*.86,.42,.10),.105,.050,10),p,8)
    h=q['ha_r'];x,z=h[0]-.012,h[2]+.062;s.put(*rod((x,0,z),(x,2.36,z),.0155,.0140,6),6,7);s.put(*rings([(2.34,.020,.020,x,z),(2.40,.042,.012,x,z),(2.62,.004,.003,x,z)],6),6,5);s.put(*rings([(2.12,.050,.050,x,z),(2.24,.036,.036,x,z),(2.34,.014,.014,x,z)],8,False),6,8)
    e=q['el_l']*.32+q['ha_l']*.68;n=np.array([.42,.04,.90]);n/=np.linalg.norm(n);s.shield=(e+n*.075+np.array([.05,-.05,.0]),n,.30);s.put(*disc(*s.shield[:2],.30,.085,18),2,8,np.ones(1+3*18))
    b=q['hip_l'];P=[np.array([b[0]+.115+.02*np.sin(t*2),b[1]+.10-.86*t*.62,b[2]+.16-.74*t+.16*t*t]) for t in np.linspace(0,1,5)]
    for i in range(4):s.put(*rod(P[i],P[i+1],.020 if i else .016,.020 if i<3 else .010,5),0,6 if i else 8)
    return s
def sitter():
    s=Man(OM,1.68,arms=arms(((.40,-.80,.44),(.10,-.44,.88)),((-.40,-.80,.44),(-.10,-.44,.88))));q=s.q;dy=q['hip_l'][1]-.15;V=s.V=s.V-np.array([0,dy,0]);s.q=joints(V);arm=WM[:,2:6].sum(1)
    v,f,_=sub(V,lambda f:np.mean(arm[f])<.55 and np.mean(V[f,1])>.10,('helper-tights',));v=relax(v+normals(v,f)*.028,f,8,.5)
    low=rings([(.0,.33,.27,0,.12),(.035,.37,.31,0,.12),(.12,.35,.30,0,.11),(.21,.24,.23,0,.05),(.32,.17,.15,0,0)],20)
    kn=[rings([(.02,.09,.11,g*.27,.17),(.08,.145,.17,g*.27,.17),(.18,.12,.14,g*.255,.16),(.235,.05,.06,g*.24,.15)],10) for g in(-1,1)]
    v2,f2=union([(v,f),low,*kn],.013,6,480);s.put(v2,f2,0,0);s.sleeves(.024,.034,90).hands().head(320);beard(s,long=.85);felt_hat(s);cuffs(s,1,.060,.030)
    for g in(-1,1):s.put(*rings([(.0,.035,.075,g*.07,.40),(.035,.046,.090,g*.07,.40),(.075,.030,.060,g*.07,.385)],7),0,6)
    return s
def pyre():
    # костёр: поленья шалашом, угли и камни вокруг
    s=type('P',(),{})();s.P=[];s.h=1.0;R=np.random.default_rng(5);put=lambda V,F,m:s.P.append((np.array(V,float),[list(f) for f in F],np.full(len(V),6),np.full(len(V),m),np.zeros(len(V))))
    def log(a,b,r0,r1,n=7,k=3):
        a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);x=np.cross(d,[0,1.,0]) if abs(d[1])<.95 else np.cross(d,[1.,0,0]);x/=np.linalg.norm(x);y=np.cross(d,x);V=[];F=[];w=R.uniform(.86,1.12,n);bend=R.normal(0,.018,(k+1,3));bend[0]=bend[-1]=0
        for j in range(k+1):
            c=a+(b-a)*j/k+bend[j];r=r0+(r1-r0)*j/k
            for i in range(n):t=2*np.pi*i/n;V.append(c+(x*np.cos(t)+y*np.sin(t))*r*w[i]*R.uniform(.95,1.05))
        for j in range(k):
            for i in range(n):p=j*n+i;q=j*n+(i+1)%n;F.append([p,q,q+n,p+n])
        F.append(list(range(n))[::-1]);F.append([k*n+i for i in range(n)]);put(V,F,7)
    for i in range(7):
        t=i*.8976+R.uniform(-.14,.14);r=R.uniform(.74,.92);u=t+3.14159+R.uniform(-.5,.5);log((np.sin(t)*r,.05,np.cos(t)*r),(np.sin(u)*.11,R.uniform(.70,.92),np.cos(u)*.11),R.uniform(.066,.090),R.uniform(.045,.060))
    for t in(.4,2.5,4.4):log((np.sin(t)*.62,.055,np.cos(t)*.62),(np.sin(t+2.5)*.50,.075,np.cos(t+2.5)*.50),.060,.052)
    put(*rings([(.0,.66,.66,0,0),(.05,.52,.52,0,0),(.09,.28,.28,0,0)],14),11)
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1);iv=np.array([v.co[:] for v in bm.verts]);bm.verts.index_update();jf=[[v.index for v in f.verts] for f in bm.faces];bm.free()
    for i in range(15):
        t=i*.41888+R.uniform(-.08,.08);r=1.10+R.uniform(-.05,.07);q=iv*(1+R.normal(0,.10,(len(iv),1)))*np.array([R.uniform(.11,.17),R.uniform(.08,.12),R.uniform(.10,.15)]);c,z=np.cos(t),np.sin(t);q=np.c_[q[:,0]*c+q[:,2]*z,q[:,1],q[:,2]*c-q[:,0]*z];put(q+[np.sin(t)*r,.045,np.cos(t)*r],jf,10)
    return s
WHO=dict(pyre=pyre,sitter=sitter,man=man,elder=elder,woman=woman,boy=boy,girl=girl,batyr=batyr)
COL={0:(.20,.13,.42),1:(.55,.08,.10),2:(.55,.34,.22),3:(.05,.035,.03),4:(.80,.78,.74),5:(.30,.32,.35),6:(.10,.06,.04),7:(.26,.15,.07),8:(.75,.45,.10),9:(.72,.71,.69),10:(.3,.29,.28),11:(.9,.25,.05),12:(.06,.04,.03),13:(.5,.1,.1)}
def join(s):
    V=np.concatenate([p[0] for p in s.P]);n=0;F=[]
    for p in s.P:
        for f in p[1]:
            for k in range(1,len(f)-1):F.append([f[0]+n,f[k]+n,f[k+1]+n])
        n+=len(p[0])
    return V,F,np.concatenate([p[2] for p in s.P]),np.concatenate([p[3] for p in s.P]),np.concatenate([p[4] for p in s.P])
if __name__=='__main__':
    names=sys.argv[1:] or list(WHO);import pickle
    for n in names:
        bpy.ops.wm.read_factory_settings(use_empty=True);s=WHO[n]();V,F,part,mat,w=join(s);print(n,'вершин',len(V),'треугольников',len(F));pickle.dump(dict(V=V,F=F,part=part,mat=mat,w=w,h=s.h) if n=='pyre' else dict(V=V,F=F,part=part,mat=mat,w=w,q=s.q,h=s.h,k=skull(s),eyes=[s.V[ids('joint-%s-eye'%c)].mean(0) for c in'lr'],mouth=s.V[ids('joint-mouth')].mean(0),shield=getattr(s,'shield',None)),open(f'/home/claude/folk/{n}.pkl','wb'))
        scene(300,520,20);c=np.array([COL[m] for m in mat]);add(n,V,F,colors=c);shoot(f'/tmp/w_{n}_0.png',25,10,4.4,.95);shoot(f'/tmp/w_{n}_1.png',150,18,4.4,.95)
