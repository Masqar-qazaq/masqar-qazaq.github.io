# игроки: палуан (он же всадник), мальчик, төреші, девушка. Тела MakeHuman (CC0), одежда — из who.py; у каждой точки веса костей
import sys;sys.path.insert(0,'/home/claude/folk')
from who import *
import pickle
APOSE=lambda sp=.62,el=.22:(lambda V:stand(V,sp,el))
def pants(s,puff=.030,tris=150,mat=1,y0=.37,top=9):
    V=s.V
    for k,p,b in(('l',4,(6,7)),('r',5,(9,10))):
        kn=s.q['knee_'+k];hp=s.q['hip_'+k];lo=kn[1]*y0/.48
        v,f,_=sub(V,lambda f:np.mean(WM[f][:,list(b)].sum(1))>.42 and lo<np.mean(V[f,1])<top,('helper-tights',));N=normals(v,f);t=np.clip((hp[1]+.05-v[:,1])/.25,0,1)*np.clip((v[:,1]-lo)/.10,.35,1);v=relax(v+N*(puff*t)[:,None],f,4,.5);o=mk(v,f);caps(o);v,f=grab_mesh(o);drop(o);v,f=thin(v,f,tris);s.put(v,f,p,mat)
    return s
def shoes(s,puff=.013,tris=110,mat=6,top=.88):
    V=s.V
    for k,p,b in(('l',4,(7,8)),('r',5,(10,11))):
        kn=s.q['knee_'+k];v,f,_=sub(V,lambda f:np.mean(WM[f][:,list(b)].sum(1))>.5 and np.mean(V[f,1])<kn[1]*top,('helper-tights',));N=normals(v,f);v=relax(v+N*puff,f,3,.5);v[:,1]=np.maximum(v[:,1],0);o=mk(v,f);caps(o);v,f=grab_mesh(o);drop(o);v,f=thin(v,f,tris);s.put(v,f,p,mat)
    return s
def welt(s,top=.82,mat=6,out=.010):
    # голенище: ровный край сапога поверх шаровар
    for k,p in(('l',4),('r',5)):
        kn=s.q['knee_'+k];y=kn[1]*top;v=np.concatenate([a for a,f,q,m,w in s.P if q[0]==p]);n=v[np.abs(v[:,1]-y)<.04*s.h/1.7];c=(n.max(0)+n.min(0))/2;rx,rz=(n.max(0)-n.min(0))[[0,2]]/2+out*s.h/1.7;h=.035*s.h/1.7
        s.put(*rings([(y-h*1.6,rx*.98,rz*.98,c[0],c[2]),(y-h*.5,rx*1.03,rz*1.03,c[0],c[2]),(y+h*.5,rx*1.06,rz*1.06,c[0],c[2]),(y+h*.45,rx*.80,rz*.80,c[0],c[2])],12,False),p,mat)
    return s
def coat(s,hem,flare,puff,tris,fold=.03,seed=1,slv=(.018,.02),upto=.965):
    # халат с рукавами одной поверхностью: под мышкой и на плече ни щелей, ни швов, как бы ни поднялась рука
    V=s.V;q=s.q;wa=q['sp'][1];arm=WM[:,2:6].sum(1);hip=q['hip_l'][1];m=s.h/1.7
    v,f,u=sub(V,lambda f:np.mean(arm[f])<.68 and np.mean(V[f,1])>hip-.02*s.h,('helper-tights',));v=relax(v+normals(v,f)*puff,f,8,.5)
    k,g,_=sub(V,lambda f:True,('helper-skirt',));y0,y1=k[:,1].min(),k[:,1].max();t=(y1-k[:,1])/(y1-y0);top=wa+.01*s.h;k[:,1]=top-(top-hem)*t;c=np.array([0,0,k[:,2].mean()]);a=np.arctan2(k[:,0],k[:,2]-c[2]);r=1+flare*t+fold*t*(np.sin(6*a+seed)+.6*np.sin(11*a+seed*2.3));k[:,0]*=r*1.02;k[:,2]=c[2]+(k[:,2]-c[2])*r*1.03;L=[(v,f),(k,g)]
    for n,a,b in(('l',2,3),('r',4,5)):
        el,ha=q['el_'+n],q['ha_'+n];l=np.linalg.norm(ha-el);d=(ha-el)/l;al=(V-el)@d/l;v,f,u=sub(V,lambda f:np.mean(WM[f][:,[a,b]].sum(1))>.10 and np.mean(al[f])<upto,('helper-tights',));t=np.clip((v-el)@d/l,0,1);L.append((relax(v+normals(v,f)*(slv[0]+slv[1]*t[:,None]),f,4,.5),f))
    v,f=union(L,.011*m,4,tris);f=np.array(f);N=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    # низ полы — не крышка, а тёмная полость: кто присел, у того виден подбой, а не дно
    y=v[f].mean(1)[:,1];lid=(N[:,1]<-.55)&(y<hem+.05*m);f=f[~lid]
    root=np.arange(len(v))
    def find(x):
        while root[x]!=x:root[x]=root[root[x]];x=root[x]
        return x
    for t in f:
        a,b,c=(find(i) for i in t);root[b]=a;root[find(c)]=a
    q_=np.array([find(t[0]) for t in f]);u_,n_=np.unique(q_,return_counts=True);f=f[q_==u_[n_.argmax()]] # осколки дна долой
    E={(t[i],t[(i+1)%3]) for t in f for i in range(3)};nx={}
    for a,b in E:
        if (b,a) not in E:nx.setdefault(b,[]).append(a)
    loops=[]
    while nx:
        a=next(iter(nx));L_=[a];b=nx[a].pop();nx[a] or nx.pop(a)
        while b!=a and b in nx:
            L_.append(b);c=nx[b].pop();nx[b] or nx.pop(b);b=c
        if len(L_)>2:loops.append(L_)
    G_=[]
    for L_ in loops:
        n=len(v);P=v[L_];c=P.mean(0)
        if len(L_)<9:v=np.r_[v,[c]];G_+=[[L_[i],L_[(i+1)%len(L_)],n] for i in range(len(L_))];continue
        R1=c+(P-c)*[.86,0,.86]+[0,.10*m,0];R2=c+(P-c)*[.55,0,.55]+[0,.17*m,0];v=np.r_[v,R1,R2,[c+[0,.18*m,0]]];k_=len(L_)
        for i in range(k_):
            j=(i+1)%k_;G_+=[[L_[i],L_[j],n+j],[L_[i],n+j,n+i],[n+i,n+j,n+k_+j],[n+i,n+k_+j,n+k_+i],[n+k_+i,n+k_+j,n+2*k_]]
    print('подол: петель',[len(x) for x in loops]);nf=len(f);f=np.r_[f,np.array(G_,int)]
    # веса — от ближайших точек тела, потом сглажены по самой ткани
    from scipy.spatial import cKDTree
    B=np.concatenate([ids('body'),ids('helper-tights')]);B=B[WM[B][:,1]<.5];d,n=cKDTree(V[B]).query(v,k=16);w=1/(d+.014)**2;w/=w.sum(1,keepdims=True);W=(WM[B][n]*w[...,None]).sum(1);nb=[set() for _ in v]
    for a,b,c in f:nb[a]|={b,c};nb[b]|={a,c};nb[c]|={a,b}
    nb=[np.array(sorted(x)) for x in nb]
    for _ in range(3):W=W*.5+.5*np.array([W[x].mean(0) if len(x) else W[i] for i,x in enumerate(nb)])
    s.coat_=(v,W);A=np.stack([W[:,[2,3]].sum(1),W[:,[4,5]].sum(1)],1)[f].mean(1);part=np.where(A[:,0]>.55,2,np.where(A[:,1]>.55,3,0));part[nf:]=4 # подбой: сам за полой не проступит
    for p in(0,2,3,4):g=f[part==p];u,i=np.unique(g,return_inverse=True);s.put(v[u],i.reshape(-1,3).tolist(),p,0)
    return s
def paluan():
    s=Man([('asian-male-young',1),('universal-male-young-maxmuscle-averageweight',1)],1.76,legs=.125,arms=APOSE())
    coat(s,.66,.30,.024,980,.022,2,(.018,.018));s.hands(230,curl=(1.15,1.15));pants(s,top=.79);shoes(s);welt(s);s.head(520);return fur_hat(s,True,13,.05,12)
def bala():
    s=Man(kid('male',.80),1.24,legs=.085,arms=APOSE(.60,.25))
    coat(s,.49,.28,.016,680,.03,3,(.013,.016));s.hands(150,curl=(.8,.8));pants(s,.022,120,1,.37,top=.60);shoes(s,.010,90);welt(s);s.head(420);cap(s,8);return fur_hat(s,True,13,.035,12)
def tore():
    s=Man(YM,1.74,legs=.10,arms=APOSE(.50,.22));coat(s,.36,.16,.026,940,.03,2,(.020,.028));s.hands(180).legs(.012,90).head(420);cuffs(s,3,.056,.036);return fur_hat(s,False)
def qyz():
    s=Man([('asian-female-child',.62),('universal-female-child-averagemuscle-averageweight',.62),('asian-female-young',.38),('universal-female-young-averagemuscle-averageweight',.38)],1.42,spread=.16,elbow=.4,legs=.075,arms=APOSE(.46,.25));coat(s,.12,.40,.014,860,.055,5,(.013,.026));s.hands(150).legs(.010,60,top=.2).head(420);k=skull(s);cap(s,8,True)
    s.put(*rings([(k['chin']+.10*k['hh'],k['rx']*1.02,k['rz']*.92,0,k['cz']-.10*k['rz']),(k['top']-.40*k['hh'],k['rx']*1.08,k['rz']*1.02,0,k['cz']-.05*k['rz']),(k['top']-.22*k['hh'],k['rx']*1.05,k['rz']*1.03,0,k['cz'])],12,False,np.radians(58),2*np.pi-np.radians(58)),1,3)
    for sg in(-1,1):s.put(*rod((sg*k['rx']*.98,k['chin']+.16*k['hh'],k['cz']+.01),(sg*.082,s.h*.60,k['cz']+.108),.016,.010,6),1,3)
    return s
WHO2=dict(paluan=paluan,bala=bala,tore=tore,qyz=qyz)
# кости: таз, грудь, голова, руки, ноги, стопы
BON=['pelvis','chest','head','uarm_l','larm_l','uarm_r','larm_r','thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r','fing_l','fing_r']
def weights(s,V,part,mat):
    """вес костей — у ближайших точек тела"""
    from scipy.spatial import cKDTree
    B=np.concatenate([ids('body'),ids('helper-tights')]) if 'helper-tights' in VG else ids('body');X=s.V[B];Wb=WM[B];q=s.q;y=X[:,1];sp=q['sp'][1];hy=(q['hip_l'][1]);c=np.clip((y-(sp-.09))/.20,0,1);c=c*c*(3-2*c)
    F=np.zeros((len(B),13));F[:,0]=Wb[:,0]*(1-c);F[:,1]=Wb[:,0]*c;F[:,2]=Wb[:,1]
    for k in range(10):F[:,3+k]=Wb[:,2+k]
    out=np.zeros((len(V),13));side=X[:,0]>0
    # халат: веса уже посчитаны для целой поверхности
    t=cKDTree(s.coat_[0]);d,n=t.query(V);co=(d<1e-6)&(mat==0);Wc=s.coat_[1][n[co]];out[co,0]=Wc[:,0]*(1-(k:=(lambda c:c*c*(3-2*c))(np.clip((V[co,1]-(sp-.09))/.20,0,1))));out[co,1]=Wc[:,0]*k;out[co,2]=Wc[:,1];out[co,3:]=Wc[:,2:]
    for p in np.unique(part):
        ix=np.where((part==p)&~co)[0]
        if not len(ix):continue
        if p==1:out[ix,2]=1;continue
        ok={0:Wb[:,2:6].sum(1)<.75,2:(Wb[:,2:4].sum(1)>.02)|(Wb[:,0]>.5),3:(Wb[:,4:6].sum(1)>.02)|(Wb[:,0]>.5),4:Wb[:,6:9].sum(1)>.05,5:Wb[:,9:12].sum(1)>.05}[int(p)];j=np.where(ok)[0];t=cKDTree(X[j]);d,n=t.query(V[ix],k=14);w=1/(d+.012)**2;w/=w.sum(1,keepdims=True);out[ix]=(F[j][n]*w[...,None]).sum(1)
        if p in(2,3): # сапог и рукав не тянутся за другой стороной
            out[ix][:, :]=out[ix]
    # коса и низ платка у девочки — чуть за грудью
    lo=(part==1)&(mat==3)&(V[:,1]<q['neck'][1]-.03);k=np.clip((q['neck'][1]-.03-V[lo,1])/.12,0,.9);out[lo]=0;out[lo,2]=1-k;out[lo,1]=k
    # полы халата: ниже бёдер тянутся за обеими ногами мягко
    sk=(part==0)&(V[:,1]<hy);t=np.clip((hy-V[sk,1])/.30,0,1);a=out[sk].copy();m=(a+a[:,[0,1,2,3,4,5,6,10,11,12,7,8,9]])/2;x=np.clip(1-np.abs(V[sk,0])/.10,0,1)[:,None]*.5;a=a*(1-x)+m*x;out[sk]=a
    m=s.h/1.7
    # пальцы — отдельная кость: раскрыть ладонь или сжать кулак
    out=np.c_[out,np.zeros((len(V),2))]
    for p_,k,la,fi in((2,'l',4,13),(3,'r',6,14)):
        H=s.hand[k];ix=np.where((part==p_)&(mat==2))[0];n=np.cos(H['A']/2)*H['x']+np.sin(H['A']/2)*H['z'];t=np.clip((V[ix]-H['o'])@n/(.016*m)+.5,0,1);out[ix]=0;out[ix,la]=1-t;out[ix,fi]=t
    out[out<.03]=0;o=np.argsort(-out,1)[:,:4];w=np.take_along_axis(out,o,1);return o,w/w.sum(1,keepdims=True)
if __name__=='__main__':
    for n in sys.argv[1:] or list(WHO2):
        bpy.ops.wm.read_factory_settings(use_empty=True);s=WHO2[n]();V,F,part,mat,w=join(s);bi,bw=weights(s,V,part,mat);print(n,'точек',len(V),'треугольников',len(F))
        pickle.dump(dict(V=V,F=F,part=part,mat=mat,w=w,bi=bi,bw=bw,q=s.q,h=s.h,k=skull(s),eyes=[s.V[ids('joint-%s-eye'%c)].mean(0) for c in'lr'],mouth=s.V[ids('joint-mouth')].mean(0),hand=s.hand),open(f'/home/claude/oiyn/out/{n}.pkl','wb'))
        scene(380,520,16);c=np.array([COL[m] for m in mat]);keep=~np.isin(mat,[12,13]);fk=np.array(F);fk=fk[keep[fk[:,0]]];add(n,V,fk.tolist(),colors=c);shoot(f'/home/claude/oiyn/pre/f_{n}_0.png',25,8,4.0,s.h*.52);shoot(f'/home/claude/oiyn/pre/f_{n}_1.png',160,8,4.0,s.h*.52)
