# вещи, которые не шьются, а лепятся: сапоги, штаны, пояс, рубаха в вороте, узор кромки
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from pisir import *;from sdf import Clay
import pickle
SK_=pickle.load(open('/home/claude/adam/suyek.pkl','rb'));from kozgal import ID,NM,PA
def ornament(W=512,H=192):
    """полоса узора «қошқар мүйіз»: стебель и два завитка бараньих рогов, между парами ромб; белое — нить"""
    from sdf import spl
    k=4;im=np.zeros((H*k,W*k),np.uint8)
    def line(P,w0,w1):
        Q=spl(np.c_[np.array(P,float),np.zeros((len(P),3))],14)[:,:2]*k
        for i,(p,q) in enumerate(zip(Q[:-1],Q[1:])):cv2.line(im,tuple(int(round(v)) for v in p),tuple(int(round(v)) for v in q),255,max(1,int(round((w0+(w1-w0)*i/len(Q))*k))),cv2.LINE_AA)
    poly=lambda P:cv2.fillPoly(im,[np.round(np.array(P)*k).astype(np.int32)],255,cv2.LINE_AA)
    for x in(0,256,512):
        for g in(-1,1):line([(x,150),(x+g*3,104),(x+g*20,48),(x+g*56,24),(x+g*92,42),(x+g*104,84),(x+g*84,118),(x+g*54,108),(x+g*50,78),(x+g*70,70)],13,9)
        line([(x,184),(x,150),(x,128)],15,15);poly([(x,8),(x+13,34),(x,60),(x-13,34)])
        for g in(-1,1):line([(x,166),(x+g*26,158),(x+g*46,170),(x+g*40,184)],10,7)
    for x in(128,384):poly([(x,128),(x+17,156),(x,184),(x-17,156)]);poly([(x,10),(x+9,24),(x,38),(x-9,24)])
    return cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)/255.
ORN=ornament()
def orn(u,v):
    H,W=ORN.shape;return nd.map_coordinates(np.hstack([ORN,ORN[:,:4]]),[np.clip(v,0,1)*(H-1),(u%1.)*W],order=1,mode='nearest')
def leg(sk='m',top=.42,boot=1.,baggy=1.):
    """левая нога: штанина, заправленная в сапог; правая — зеркально. Возвращает (сапог, штанина): по (V,T)"""
    p=SK_['B'][sk]['piv'];s=p[ID['calf_l']][1]/.49;hip,kn,an,to=p[ID['thigh_l']],p[ID['calf_l']],p[ID['foot_l']],p[ID['toe_l']];f=to-an;f[1]=0;f/=np.linalg.norm(f);R=np.array([[f[2],0,-f[0]],[0,1,0],[f[0],0,f[2]]]) # строки — оси: вбок, вверх, вперёд
    L=lambda x,y,z:np.array([an[0],0,an[2]])+s*(x*R[0]+y*R[1]+z*R[2]);ax=lambda y:an+(kn-an)*((y*s-an[1])/(kn[1]-an[1]))
    c=Clay();side=R[0]
    # стопа: колодка, каблук, чуть поднятый нос
    c.tube([L(0,.062,-.040),L(0,.050,.03),L(.002,.040,.10),L(.004,.034,.165),L(.004,.040,.212)],np.array([.037,.042,.047,.036,.012])*s,np.array([.046,.048,.034,.024,.010])*s,side=side,k=.02*s)
    c.ell(L(0,.040,-.036),np.array([.036,.040,.036])*s,R,k=.02*s)
    # голенище
    t=top;q=[ax(.075),ax(.11),ax(.17),ax(.25),ax(.33),ax(t)];c.tube(q,np.array([.043,.043,.047,.055,.060,.062])*s*boot,np.array([.050,.047,.050,.060,.066,.068])*s*boot,side=side,k=.03*s)
    c.tube([ax(t-.012),ax(t+.006)],np.array([.066,.066])*s*boot,np.array([.072,.072])*s*boot,side=side,k=.006*s,cap=.3)
    # складки у щиколотки и на голенище
    A=lambda y,a,r:ax(y)+s*r*(R[0]*np.sin(a)+R[2]*np.cos(a))
    for y,h,w,a0,a1 in((.115,-.0042,.0075,-1.3,1.5),(.140,-.0036,.008,-1.7,.9),(.098,-.0034,.007,-.9,1.7),(.175,-.0028,.010,1.2,4.6),(.150,-.0036,.009,1.7,4.4),(.215,-.0022,.012,-1.2,1.2)):
        c.stroke([A(y+.010*np.sin(3*a),a,.052) for a in np.linspace(a0,a1,7)],np.array([0,.6,1,1,1,.6,0])*h*s,w*s)
    lo=np.minimum(L(-.08,-.01,-.10),np.minimum(ax(t+.05),L(.08,0,.24)))-.10*s;hi=np.maximum(L(.08,.0,.24),ax(t+.05))+.10*s;V,T=c.mesh(lo,hi,.0042*s,mirror=False);V[:,1]=np.maximum(V[:,1],.018*s*0+.0);sole=np.clip((.014*s-V[:,1])/(.006*s),0,1)
    # подошва плоская, под сводом выемка перед каблуком
    z=(V-L(0,0,0))@R[2]/s;arch=.012*np.exp(-((z-.012)/.030)**2)+.014*np.clip((z-.15)/.07,0,1)**2;V[:,1]=np.maximum(V[:,1],arch*s)
    # штанина: свободная, нависает над голенищем
    d=Clay();b=baggy;d.tube([hip+np.array([-.012,.02,0])*s,hip+(kn-hip)*.35,hip+(kn-hip)*.75,kn,ax(t+.03),ax(t-.030)],np.array([.088,.086,.080,.078,.080,.062])*s*b,np.array([.098,.094,.086,.084,.086,.066])*s*b,side=side,k=.03*s)
    rng=np.random.default_rng(3)
    for i in range(16):
        y0=t+.02+.34*rng.random();a0=rng.random()*6.28;d.stroke([A(y0+.03*k*(rng.random()-.3),a0+.35*k,.084) for k in range(5)],np.array([0,.8,1,.7,0])*(-.006 if i%2 else .005)*s,(.010+.008*rng.random())*s)
    for a0 in np.linspace(0,6.28,7,endpoint=False):d.stroke([A(t+.050-.010*k,a0+.24*k,.082) for k in range(4)],np.array([0,1,1,0])*.006*s,.010*s)
    V2,T2=d.mesh(np.minimum(hip,ax(t-.05))-.14*s,np.maximum(hip,kn)+.14*s,.0065*s,mirror=False);return(V,T),(V2,T2)
def flip(m):V,T=m;return V*[-1,1,1],T[:,::-1]
def band(V,F,y,h=.05,th=.006,n=72,cz=None,seg=30,tilt=0.,arm=None):
    """пояс по настоящему обхвату одежды на высоте y: подробная и лёгкая сетка"""
    p=V[(abs(V[:,1]-y)<h*.62)&(np.ones(len(V),bool) if arm is None else arm<.5)];c=np.array([0,(p[:,2].max()+p[:,2].min())/2]);k=np.abs(p[:,0])<.26;p=p[k];a=np.arctan2(p[:,0],p[:,2]-c[1]);r=np.hypot(p[:,0],p[:,2]-c[1]);A=np.linspace(-np.pi,np.pi,n,endpoint=False);R=np.array([np.percentile(r[np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.10],92) for t in A])
    for _ in range(3):R=(np.roll(R,1)+2*R+np.roll(R,-1))/4
    def build(m,prof):
        B=np.linspace(-np.pi,np.pi,m,endpoint=False);Q=np.interp(B,A,R,period=2*np.pi);v=[];f=[];j=len(prof)
        for t,q in zip(B,Q):
            for dy,dr in prof:v.append((np.sin(t)*(q+dr),y+dy*h/2-tilt*np.cos(t),c[1]+np.cos(t)*(q+dr)))
        for i in range(m):
            for k in range(j-1):a0=i*j+k;b0=((i+1)%m)*j+k;f+=[(a0,b0,b0+1),(a0,b0+1,a0+1)]
        return np.array(v),np.array(f)
    hi=build(360,[(-1.,-.004),(-1.,th*.5),(-.94,th*.88),(-.8,th),(-.4,th*1.02),(0,th*1.03),(.4,th*1.02),(.8,th),(.94,th*.88),(1.,th*.5),(1.,-.004)]);lo=build(seg,[(-1.,-.004),(-.93,th),(.93,th),(1.,-.004)]);return hi,lo,dict(c=c,A=A,R=R,y=y,h=h,th=th)
def collar(sk,h=.026,out=.0035,seg=22,s0=.006):
    """стоячий воротник рубахи: по обхвату шеи в плоскости поперёк неё — сзади выше, спереди ложится в ямку"""
    B=SK_['B'][sk];V=B['V'];i=SK_['body'];ny=B['piv'][ID['neck']];k=B['piv'][ID['calf_l']][1]/.49;n=B['piv'][ID['head']]-ny;n[0]=0;n/=np.linalg.norm(n);f=np.array([0,-n[2],n[1]]);A=np.linspace(-np.pi,np.pi,48,endpoint=False);P=V[i][(np.abs(V[i][:,0])<.10*k)&(B['W'][i][:,[ID['neck'],ID['spine2'],ID['head'],ID['clav_l'],ID['clav_r']]].sum(1)>.6)]-ny
    def ring(s):
        q=P[np.abs(P@n-s)<.0055*k];x=q[:,0];z=q@f;m=np.hypot(x,z)<.088*k;x=x[m];z=z[m];c=(np.percentile(z,99)+np.percentile(z,1))/2;a=np.arctan2(x,z-c);r=np.hypot(x,z-c);R=np.array([np.median(r[np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.24]) if (np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.24).any() else np.nan for t in A]);b=np.isnan(R);R[b]=np.interp(A[b],A[~b],R[~b],period=2*np.pi)
        for _ in range(4):R=(np.roll(R,1)+2*R+np.roll(R,-1))/4
        return c,R
    T=np.array([-.6,-.2,.2,.6,1.]);L=[ring((s0+t*h)*k) for t in T];Cz=np.array([c for c,_ in L]);RR=np.array([r for _,r in L])
    # к верху шея сужается ровно: сглаживаем по высоте
    q=np.polyfit(T,Cz,1);Cz=np.polyval(q,T);m=RR.mean(0);sl=np.polyfit(T,RR.mean(1),1);RR=m[None]+np.polyval(sl,T)[:,None]-RR.mean()
    def build(m,prof):
        v=[];g=[];C=np.linspace(-np.pi,np.pi,m,endpoint=False)
        for a in C:
            for t,o in prof:
                r=np.interp(a,A,np.array([np.interp(t,T,RR[:,j]) for j in range(48)]),period=2*np.pi)+(out+o)*k;c=np.interp(t,T,Cz);v.append(ny+n*(s0+t*h)*k+f*(c+np.cos(a)*r)+np.array([np.sin(a)*r,0,0]))
        j=len(prof)
        for i in range(m):
            for q in range(j-1):a0=i*j+q;b0=((i+1)%m)*j+q;g+=[(a0,b0,b0+1),(a0,b0+1,a0+1)]
        return np.array(v),np.array(g)
    return build(120,[(-.5,.0030),(-.1,.0004),(.15,.0010),(.5,.0012),(.85,.0012),(.97,.0008),(1.02,-.0002),(1.0,-.0016),(.85,-.0024)]),build(seg,[(-.5,.0030),(.1,.0010),(.96,.0011),(1.0,-.0018)])
def patch(sk,test,out=.006,it=4):
    """кусок поверхности тела, отодвинутый наружу (рубаха в вороте, шея)"""
    B=SK_['B'][sk];V=B['V'];F=[f for f in SK_['F'] if all(test(V[i]) for i in f)];u=sorted({i for f in F for i in f});r={i:k for k,i in enumerate(u)};T=tris([tuple(r[i] for i in f) for f in F]);v=V[u].copy();N=vnormals(v,T);v=v+N*out
    nb=[set() for _ in u]
    for a,b,c in T:nb[a]|={b,c};nb[b]|={a,c};nb[c]|={a,b}
    for _ in range(it):v=v*.5+np.array([v[list(s)].mean(0) if s else v[i] for i,s in enumerate(nb)])*.5
    return v,T,np.array(u)
def refine(V,T,n=1):
    for _ in range(n):
        E={};V=list(map(tuple,V));Q=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in E:E[k]=len(V);V.append(tuple((np.array(V[a])+np.array(V[b]))/2))
            return E[k]
        for a,b,c in T:x,y,z=mid(a,b),mid(b,c),mid(c,a);Q+=[(a,x,z),(x,b,y),(z,y,c),(x,y,z)]
        V=np.array(V);T=np.array(Q)
    return V,T
if __name__=='__main__':
    from korset import show
    cv2.imwrite('/tmp/orn.png',(np.hstack([ORN,ORN])*255).astype(np.uint8))
    b,p=leg('m');print(len(b[1]),len(p[1]));bl=thin(*b,520);pl=thin(*p,260);show([(b[0],b[1],(.10,.05,.03)),(p[0],p[1],(.09,.09,.12)),(*flip(bl),(.10,.05,.03)),(*flip(pl),(.09,.09,.12))],'/tmp/leg.jpg',az=(0,60,150),c=(0,.36,.05),dist=2.6,fov=20,w=360,h=420)

def slice_(V,T,c,n):
    """ровный срез сетки плоскостью: остаётся сторона, куда не смотрит n"""
    V=np.asarray(V,float);d=(V-c)@np.asarray(n,float);P=list(map(tuple,V));key={};Q=[]
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in key:t=d[a]/(d[a]-d[b]);key[k]=len(P);P.append(tuple(V[a]+(V[b]-V[a])*t))
        return key[k]
    for t in T:
        p=[]
        for i in range(3):
            a,b=int(t[i]),int(t[(i+1)%3])
            if d[a]<=0:p.append(a)
            if (d[a]<=0)!=(d[b]<=0):p.append(cut(a,b))
        for i in range(1,len(p)-1):Q.append((p[0],p[i],p[i+1]))
    P=np.array(P);Q=np.array(Q);u,i=np.unique(Q,return_inverse=True);return P[u],i.reshape(-1,3)
