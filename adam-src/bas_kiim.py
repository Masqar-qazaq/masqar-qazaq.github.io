# головные уборы и борода: лёгкие сетки сразу, мех и волос — прядями. Всё в осях головы (метры, как у скелета)
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from bas_b import *;from shash import *
def horizon(h,y,n=36,ears=False):
    """обхват головы на высоте y"""
    V=HH[h]['V'];p=V[(np.abs(V[:,1]-y)<.007)];cz=(p[:,2].max()+p[:,2].min())/2;a=np.arctan2(p[:,0],p[:,2]-cz);r=np.hypot(p[:,0],p[:,2]-cz);A=np.linspace(-np.pi,np.pi,n,endpoint=False);R=np.array([np.percentile(r[np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.16],80) if (np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.16).any() else np.nan for t in A]);k=np.isnan(R);R[k]=np.interp(A[k],A[~k],R[~k],period=2*np.pi)
    for _ in range(3):R=(np.roll(R,1)+R*2+np.roll(R,-1))/4
    return cz,A,R
class Hat:
    def __init__(s):s.L=[]
    def add(s,V,U,T,mat,ao=1.,flex=0.,N=None):
        V=np.asarray(V,float);T=np.asarray(T,int);N=vnormals(V,T) if N is None else N;s.L.append(dict(V=V,U=np.asarray(U,float),T=T,N=N,mat=np.full(len(V),float(mat)),ao=np.broadcast_to(np.asarray(ao,float),(len(V),)).copy(),flex=np.broadcast_to(np.asarray(flex,float),(len(V),)).copy()));return s
    def rings(s,L,mat,n=28,ao=1.,wave=None,close=False,uv=(1,1),span=None):
        """L: список (cz, радиусы n точек по углу, y по углу или число, доля v)"""
        A=np.linspace(-np.pi,np.pi,n+1) if span is None else np.linspace(span[0],span[1],n+1);V=[];U=[];T=[]
        for cz,R,y,v in L:
            r=R(A) if callable(R) else np.interp(A,np.linspace(-np.pi,np.pi,len(R),endpoint=False),R,period=2*np.pi);yy=y(A) if callable(y) else np.full(n+1,y)
            for a,q,z in zip(A,r,yy):V.append((np.sin(a)*q,z,cz+np.cos(a)*q));U.append(((a+np.pi)/(2*np.pi)*uv[0],v*uv[1]))
        m=n+1
        for j in range(len(L)-1):
            for i in range(n):a=j*m+i;T+=[(a,a+1,a+1+m),(a,a+1+m,a+m)]
        V=np.array(V);T=np.array(T);N=weld(V,T);return s.add(V,U,T,mat,ao if np.ndim(ao)==0 else np.repeat(np.asarray(ao),m),0,N)
    def strips(s,t,mat,ao=None,flex=1.):V,U,T,Q,O=t;return s.add(V,U,T,mat,(.45+.55*Q) if ao is None else ao,Q*flex,O)
    def out(s):
        o=0;R={k:[] for k in('V','U','N','mat','ao','flex')};T=[]
        for l in s.L:
            for k in R:R[k].append(l[k])
            T.append(l['T']+o);o+=len(l['V'])
        R={k:np.concatenate(v) for k,v in R.items()};R['T']=np.vstack(T);return R
def furband(s,h,y0,y1,out0,out1,rng,mat=9,mstrip=10,n=26,rows=5,cards=150,L=.030,w=.028,yf=None,slope=0.,lod=0,shells=9):
    """меховая опушка вокруг головы"""
    cz0,_,R0=horizon(h,y0);cz1,_,R1=horizon(h,min(y1,HH[h]['top']-.012));Yo=(lambda A:slope*np.cos(A)) if yf is None else yf;A0=np.linspace(-np.pi,np.pi,len(R0),endpoint=False);lump=.0035*np.sin(A0*5+1.3)+.0030*np.sin(A0*8+4.)
    def ring(e,up):
        P=[]
        for j in range(rows+1):
            t=j/rows;f=np.pi*(.04+.92*t);b=np.sin(f)**.55;P.append((cz0+(cz1-cz0)*t,(R0*(1-t)+R1*t)+.004+(out0+(out1-out0)*t+lump)*b+e*np.sin(f),(lambda B,y=y0+(y1-y0)*t-np.cos(f)*(.004+e*.75)-up:y+Yo(B)),t))
        return P
    m=n if lod==0 else 14;s.rings(ring(0,0),mat,n=m,ao=[.55,.8,.95,1,.9,.6],uv=(6,1));K=shells if lod==0 else 3 if lod==1 else 0
    for i in range(K):
        q=(i+1)/K;s.rings(ring(L*.62*q,-L*.12*q*q),18,n=m,ao=[.55,.8,.95,1,.9,.6],uv=(6,1));s.L[-1]['flex'][:]=q
    if lod<2:
        m=cards if lod==0 else cards//4;a=np.linspace(-np.pi,np.pi,m,endpoint=False)+rng.random(m)*.06;q=rng.random(m)*.92+.04;f=np.pi*(.04+.92*q);r0=np.interp(a,A0,R0,period=2*np.pi);r1=np.interp(a,A0,R1,period=2*np.pi);r=(r0*(1-q)+r1*q)+.004+(out0+(out1-out0)*q+np.interp(a,A0,lump,period=2*np.pi))*np.sin(f)**.55;zc=cz0+(cz1-cz0)*q;e=np.c_[np.sin(a),0*a,np.cos(a)];P=np.c_[np.sin(a)*r,y0+(y1-y0)*q-np.cos(f)*.004+Yo(a),zc+np.cos(a)*r];N=e*np.sin(f)[:,None]-np.c_[0*a,np.cos(f),0*a];N/=np.linalg.norm(N,axis=1)[:,None];tan=np.c_[np.cos(a),0*a,-np.sin(a)]
        D=tan*(rng.random(m)-.5)[:,None]*1.3+np.c_[0*a,.25+.35*q,0*a]+e*.5;kq=q>.22;s.strips(fur(P[kq],N[kq],D[kq],L*(.72 if lod==0 else .95),w*(.55 if lod==0 else 1.5),rng,seg=3 if lod==0 else 2,lift=.70,droop=.0),mstrip)
    return s
def dome(s,h,y0,tall,mat=8,n=28,rows=6,puff=.010,point=.0,squash=1.,uv=(1,1),lod=0,cx=0.):
    """матерчатый верх: от опушки к макушке"""
    top=HH[h]['top'];cz0,_,R0=horizon(h,min(y0,top-.014));L=[];rows=rows if lod==0 else 3
    for j in range(rows+1):
        t=j/rows;u=np.sin(t*np.pi/2);c=np.cos(t*np.pi/2);k=c**(.78*squash) if t<1 else .02;L.append((cz0-.004*u,R0*max(k,.02)+puff*np.sin(np.pi*min(1,t*1.15+.05))*(1-t*.4),y0+(top+tall-y0)*(u*(1-point)+point*t**1.6),t))
    return s.rings(L,mat,n=n if lod==0 else 14,ao=np.linspace(.75,1,rows+1),uv=uv)
def borik(h,lod=0,seed=5,tall=.070,band=(-.015,.047),plume=False,cards=150,shells=9):
    """бөрік: бархатный верх из четырёх клиньев, широкая меховая опушка, снизу полоска подкладки"""
    rng=np.random.default_rng(seed);H=HH[h];s=Hat();e=H['eye']['l']['c'][1];k=(H['top']-e)/.115;y0=e+(.046+band[0])*k;y1=e+(.046+band[1])*k;sl=lambda A:.003*k*np.cos(A)
    dome(s,h,y1-.014*k,tall*k,lod=lod,puff=.016*k,squash=.80);furband(s,h,y0,y1,.024*k,.020*k,rng,cards=cards,L=.015*k,w=.022*k,yf=sl,lod=lod,shells=shells)
    if lod<2:
        cz,_,R=horizon(h,y0);s.rings([(cz,R+.0015*k,lambda A:y0-.0045*k+sl(A),0),(cz,R+.0050*k,lambda A:y0-.0050*k+sl(A),.02),(cz,R+.0060*k,lambda A:y0+.004*k+sl(A),.06),(cz,R+.016*k,lambda A:y0+.006*k+sl(A),.07)],8,n=26 if lod==0 else 14,ao=[.55,.9,.7,.3])
    if plume and lod==0:
        # перья филина на девичьей шапке
        cz=horizon(h,y1)[0];P=[];t=np.linspace(0,1,5)
        for i in range(7):
            a=(rng.random()-.5)*1.6;b=(rng.random()-.5)*.9;q=np.c_[np.sin(a)*.045*t**1.2,.105*t*(.8+.4*rng.random()),np.sin(b)*.040*t**1.2-.02*t*t]*k;P.append(q+np.array([0,H['top']+tall*k-.012,cz]))
        s.strips(ribbons(np.array(P),np.full(7,.020*k),np.full(7,.030*k),rng.integers(0,4,7),np.tile([1.,0,.3],(7,1)),np.tile([0,0,1.],(7,1)),rng=rng),16)
    return s.out()
def tymaq(h,lod=0,seed=6,cards=120,shells=9):
    """зимний тымақ: мех вокруг лица, уши и затылок до плеч, верх из сукна клиньями"""
    rng=np.random.default_rng(seed);H=HH[h];s=Hat();e=H['eye']['l']['c'][1];k=(H['top']-e)/.115;y0=e+.030*k;y1=e+.092*k;dome(s,h,y1-.014*k,.050*k,lod=lod,point=.18,puff=.012)
    furband(s,h,y0,y1,.020*k,.014*k,rng,cards=cards,L=.030*k,w=.030*k,yf=lambda A:.012*k*np.cos(A),lod=lod,shells=shells)
    # наушники и назатыльник: сукно снаружи, мех по краю и изнутри
    c0=horizon(h,e+.02*k);c1=horizon(h,e-.05*k);a0=np.radians(58);n=20 if lod==0 else 10;yb=lambda A:e-(.128+.030*np.cos(A)*-1)*k
    prof=[(c0[0],c0[2]+.026*k,y0+.012*k,0.),(c0[0]-.002,c0[2]*1.02+.032*k,e+.0*k,.25),(c1[0]-.006*k,c1[2]*1.04+.036*k,e-.055*k,.6),(c1[0]-.010*k,c1[2]*1.10+.040*k,yb,1.)];s.rings([(c,R,y,1-v) for c,R,y,v in prof[::-1]],8,n=n,ao=[.9,1,.9,.7],span=(a0,2*np.pi-a0))
    if lod<2:
        m=(110,34)[lod];ed=rng.random(m)*2-1;A=[];P=[];N=[];D=[]
        # передний край (у щёк) с двух сторон и низ
        for i in range(m):
            if i<m*.55:
                g=1 if i%2 else -1;t=rng.random();q=np.interp(t,[0,.25,.6,1],[0,1,2,3]);j=min(2,int(q));f=q-j;a=a0*g;r=lambda z,B:np.interp(B,np.linspace(-np.pi,np.pi,len(z),endpoint=False),z,period=2*np.pi);R_=r(prof[j][1],a)*(1-f)+r(prof[j+1][1],a)*f;Y=[(p[2](np.array([a]))[0] if callable(p[2]) else p[2]) for p in prof];y=Y[j]*(1-f)+Y[j+1]*f;z=prof[j][0]*(1-f)+prof[j+1][0]*f;P.append((np.sin(a)*R_,y,z+np.cos(a)*R_));e_=np.array([np.sin(a),0,np.cos(a)]);tn=np.array([np.cos(a),0,-np.sin(a)])*g;N.append(e_);D.append(-tn*.9+e_*.15+np.array([0,-.35,0]))
            else:
                a=a0+(2*np.pi-2*a0)*rng.random();z,R_,_=prof[3][0],prof[3][1],0;r_=np.interp((a+np.pi)%(2*np.pi)-np.pi,np.linspace(-np.pi,np.pi,len(R_),endpoint=False),R_,period=2*np.pi);P.append((np.sin(a)*r_,yb(a),z+np.cos(a)*r_));e_=np.array([np.sin(a),0,np.cos(a)]);N.append(e_);D.append(np.array([0,-1.,0])+e_*.2)
        N=np.array(N);s.strips(fur(np.array(P,float),N,np.array(D),.036*k,.034*k*(1 if lod==0 else 1.8),rng,seg=3 if lod==0 else 2,lift=.25,droop=.3),10)
    return s.out()
def qalpaq(h,lod=0):
    """белый войлочный калпак: отогнутые поля с чёрной каймой, высокий верх четырьмя клиньями"""
    H=HH[h];s=Hat();e=H['eye']['l']['c'][1];k=(H['top']-e)/.115;y0=e+.040*k;cz,_,R=horizon(h,y0);top=H['top'];sl=lambda A,y:y+.012*k*np.cos(A)**2
    flare=lambda A:1+.10*np.cos(2*A)
    s.rings([(cz,R+.003*k,lambda A:sl(A,y0),0),(cz,lambda A:np.interp(A,np.linspace(-np.pi,np.pi,36,endpoint=False),R,period=2*np.pi)+.022*k*flare(A),lambda A:sl(A,y0-.006*k),.15),(cz,lambda A:np.interp(A,np.linspace(-np.pi,np.pi,36,endpoint=False),R,period=2*np.pi)+.036*k*flare(A),lambda A:sl(A,y0+.024*k),.6),(cz,lambda A:np.interp(A,np.linspace(-np.pi,np.pi,36,endpoint=False),R,period=2*np.pi)+.030*k*flare(A),lambda A:sl(A,y0+.056*k),1.)],12,n=32 if lod==0 else 14,ao=[.5,.9,1,1])
    L=[]
    for t in((0,.12,.28,.46,.64,.80,.92,1.) if lod==0 else(0,.3,.65,1.)):L.append((cz-.006*t,R*(1.02-.10*t-.88*t**2.6)+.004*k,y0+.010*k+(top+.105*k-y0)*t,1.5+t))
    s.rings(L,12,n=32 if lod==0 else 14,ao=[.6]+[1]*(len(L)-1));return s.out()
def dulyga(h,lod=0):
    """дулыға: железный шлем с шишаком и кольчужной бармицей по бокам и сзади"""
    H=HH[h];s=Hat();e=H['eye']['l']['c'][1];kk=(H['top']-e)/.115;y0=e+.034*kk;top=H['top'];cz,_,R=horizon(h,y0);cz1,_,R1=horizon(h,min(y0+.045*kk,top-.014));n=30 if lod==0 else 14
    s.rings([(cz,R+.006*kk,y0,0),(cz,R+.009*kk,y0+.010*kk,.1),(cz1,R1+.008*kk,y0+.045*kk,.4),(cz1,R1*.70,top+.012*kk,.7),(cz1,R1*.34,top+.040*kk,.88),(cz1,R1*.10,top+.070*kk,.96),(cz1,R1*.03,top+.115*kk,1.)],13,n=n,ao=[.6,.9,1,1,1,1,1])
    # бармица: от виска до виска через затылок
    s.rings([(cz,R+.007*kk,y0+.004*kk,0),(cz,R+.012*kk,y0-.045*kk,.5),(cz-.004*kk,R+.020*kk,y0-.100*kk,1.),(cz-.008*kk,R+.034*kk,y0-.150*kk,1.5)],13,n=n,ao=[.45,.6,.7,.75],span=(.62,2*np.pi-.62),uv=(6,3))
    return s.out()
def taqiya(h,lod=0,grow=0.):
    H=HH[h];s=Hat();e=H['eye']['l']['c'][1];k=(H['top']-e)/.115;y0=e+.052*k;top=H['top'];cz,_,R=horizon(h,y0);cz1,_,R1=horizon(h,y0+.026*k);R=R+grow*k;R1=R1+grow*k;top=top+grow*.6*k;s.rings([(cz,R+.0045*k,y0,0),(cz,R+.0085*k,y0+.004*k,.05),(cz1,R1*1.0+.010*k,y0+.030*k,.34),(cz1,R1*.93+.007*k,y0+.046*k,.5),(cz1,R1*.62,top+.004*k,.72),(cz1,R1*.30,top+.013*k,.88),(cz1,R1*.02,top+.016*k,1.)],17,n=28 if lod==0 else 12,ao=[.7,.9,1,1,1,1,1]);return s.out()
def lipline(h):
    """середина лица в профиль: под носом (ys), верхняя губа (yp), смык губ (ym)"""
    H=HH[h];V=H['V'];e=H['eye']['l']['c'];k=(H['top']-e[1])/.115;m=(np.abs(V[:,0])<.004*k)&(V[:,2]>e[2]-.01*k)&(V[:,1]<e[1]-.02*k)&(V[:,1]>e[1]-.095*k);y=V[m,1];z=V[m,2];Y=np.linspace(e[1]-.090*k,e[1]-.025*k,131);Z=np.array([z[np.abs(y-t)<.0022*k].max() if (np.abs(y-t)<.0022*k).any() else np.nan for t in Y]);g=np.isnan(Z);Z[g]=np.interp(Y[g],Y[~g],Z[~g]);it=int(np.argmax(Z));lo=np.arange(it-1,0,-1);i=it
    while i>1 and not(Z[i-1]>Z[i] and Z[i]<=Z[i+1]) :i-=1
    js=i;i=js
    while i>1 and not(Z[i-1]<Z[i] and Z[i]>=Z[i+1]):i-=1
    jp=i
    while i>1 and not(Z[i-1]>Z[i] and Z[i]<=Z[i+1]):i-=1
    return Y[js],Y[jp],Y[i],k,e
MURT=dict(a=dict(X=.0270,L=.0098,drop=.0045,hang=0.,th=1.),b=dict(X=.0240,L=.0082,drop=.0030,hang=0.,th=.85),c=dict(X=.0285,L=.0105,drop=.0055,hang=.015,th=1.1),d=dict(X=.0262,L=.0090,drop=.0065,hang=.007,th=.9))
_LOW={}
def _skin(h):
    """кожа такая, какой её рисует страница (лёгкая сетка), обе половины"""
    if 'L' not in _LOW:_LOW['L']=low(2400)
    L0=_LOW['L'];v=put(HH[h]['V'][SV],L0);V2=np.vstack([v,v*[-1,1,1]]);T2=np.vstack([L0[0],L0[0][:,::-1]+len(v)]);return V2,vnormals(V2,T2),T2
def _murt(s,h,style,lod,rng):
    """аккуратные усы: пряди лежат рядами, зачёсаны от середины вбок и вниз, край ровный, концы сходят на нет"""
    from scipy.spatial import cKDTree
    q=MURT[style];H=HH[h];ys,yp,ym,k,e=lipline(h);hh=ys-yp;V,N,TT=_skin(h);tr=Tree(V,TT);fn=np.cross(V[TT[:,1]]-V[TT[:,0]],V[TT[:,2]]-V[TT[:,0]]);fn/=np.linalg.norm(fn,axis=1)[:,None]
    def on(x,y):
        O=np.c_[x,y,np.full(len(x),e[2]+.4)];r=tr.ray(O,np.tile([0,0,-1.],(len(x),1)));t,i=r[0],r[1];t=np.where(np.isfinite(t)&(i>=0),t,.4+.03*k);n=fn[np.maximum(i,0)]*.55+np.c_[x*8,0*x,0*x+.7]*.45;n/=np.linalg.norm(n,axis=1)[:,None];return e[2]+.4-t,n
    rows,cols,seg=((3,20,4),(2,8,3))[lod];X=q['X']*k;P=[];Wd=[];NN=[];AC=[]
    for sg in(-1,1):
        for r in range(rows):
            v=r/max(1,rows-1);u=(np.arange(cols)+.5+(r%2)*.5)/cols;u=u[u<1];u=u**1.08;x0=(.0012*k+u*X);top=ys-.10*hh-q['drop']*k*u**1.6;y0=top-v*.36*hh*(1-.45*u);L=q['L']*k*(1-.42*u**2)*(1-.45*v)*(.94+.12*rng.random(len(u)))+q['hang']*k*ss(.72,1.,u)
            ph=np.radians(18+52*u-55*ss(.70,1.,u)*(q['hang']>0));t=np.linspace(0,1,seg);pts=np.zeros((len(u),seg,3));xx=x0.copy();yy=y0.copy();nn=None
            for j in range(seg):
                z,n=on(sg*xx,yy);pts[:,j]=np.c_[sg*xx,yy,z]+n*((.0010+.0007*(1-v))*k*(1+.35*np.sin(np.pi*t[j])));nn=n if j==0 else nn
                a=ph+np.radians(14)*t[j]*(1-ss(.70,1.,u)*(q['hang']>0)*2.2);xx=xx+np.sin(a)*L/(seg-1);yy=yy-np.cos(a)*L/(seg-1)
            # нижний край ровный: кончик не ниже края губы посередине
            d=pts[:,-1]-pts[:,0];d/=np.linalg.norm(d,axis=1)[:,None];ac=np.cross(d,nn);ac/=np.maximum(np.linalg.norm(ac,axis=1),1e-6)[:,None];P.append(pts);NN.append(nn);AC.append(ac);Wd.append(np.full(len(u),(.0058 if lod==0 else .0100)*k*q['th'])*(1-.35*u))
    P=np.vstack(P);NN=np.vstack(NN);AC=np.vstack(AC);Wd=np.hstack(Wd);m=len(P);s.strips(ribbons(P,Wd,Wd*.45,4+rng.integers(0,4,m),AC,NN,rng=rng,u1=.78),11,flex=.0)
def saqal(h,kind='ata',lod=0,seed=8,style=None):
    """борода и усы: пряди растут от настоящей кожи — подбородок, челюсть, над губой"""
    rng=np.random.default_rng(seed);H=HH[h];s=Hat();V=H['V'];N=H['N'];e=H['eye']['l']['c'];k=(H['top']-e[1])/.115;x=np.abs(V[:,0])/k;y=(V[:,1]-e[1])/k;z=(V[:,2]-e[2])/k;fr=(z>-.075)&(V[:,2]>H['head'][2]-.02)&(N[:,2]>-.35);cut={'ata':(.55,.150,1.),'ata2':(.9,.105,.8),'batyr':(1.,.030,.7),'er':(1.,.022,.6),'murt':(1.,.02,0.)}[kind];full,length,dens=cut
    # где растёт: ниже линии от уха к углу рта; губы не трогаем
    line=-.064+.020*ss(.030,.066,x);lip=np.exp(-((y+.0625)/.0125)**2-(x/.030)**2)
    k1=fr&(y<line)&(y>-.128)&(lip<.25)&(x<(.060 if full>.7 else .034+.5*np.clip(-y-.07,0,1)))
    if kind=='ata2':k1&=~((x>.034)&(y>-.084)) # на полной щеке отдельная прядь торчала сбоку
    if dens>0:
        idx=np.nonzero(k1)[0];m=int((210,60)[lod]*dens) if lod<2 else 24;m=min(m,len(idx));w=np.interp(x[idx],[0,.03,.06],[1.6,1,.6]);pick=rng.choice(idx,m,replace=False,p=w/w.sum());R=V[pick];Nn=N[pick];L=length*np.interp(np.abs(R[:,0])/k,[0,.02,.045,.07],[1.,.85,.45,.22])*k;chin=np.interp((R[:,1]-e[1])/k,[-.12,-.09,-.07],[.85,1.,.75]);L=L*chin
        seg=(6,3,2)[min(lod,2)];t=np.linspace(0,1,seg);d=Nn*.55+np.array([0,-.75,.10]);d/=np.linalg.norm(d,axis=1)[:,None];P=np.zeros((m,seg,3));g=np.array([0,-1.,.0]);p=R-Nn*.002;P[:,0]=p;q=d.copy()
        for j in range(1,seg):
            u=j/(seg-1);q=q*(.62-.25*u)+g*(.38+.25*u);q[:,0]-=np.sign(R[:,0])*.10*u*(np.abs(P[:,j-1,0])>.012);q/=np.linalg.norm(q,axis=1)[:,None];P[:,j]=P[:,j-1]+q*(L/(seg-1))[:,None]
        P+=(rng.normal(0,1,(m,1,3))*np.array([.006,.0,.005])*k)*t[None,:,None]**1.5*(length/.12);ac=np.cross(q,Nn);ac[np.linalg.norm(ac,axis=1)<1e-3]=[1,0,0];W=(.017 if length>.05 else .012)*k*(1 if lod==0 else 1.8);oN=Nn*.5+np.c_[R[:,0]*4,0*R[:,0],0*R[:,0]+.55];oN/=np.linalg.norm(oN,axis=1)[:,None];s.strips(ribbons(P,np.full(m,W),np.full(m,W*.85),4+rng.integers(0,4,m),ac,oN,rng=rng,u1=1. if length>.05 else .62),11,flex=length/.15)
    # усы
    if lod<2:_murt(s,h,style or {'ata':'c','ata2':'a','batyr':'c','er':'a','murt':'a'}[kind],lod,rng)
    return s.out()
def show_(L,path):
    from vid import view,sheet
    cv2.imwrite(path,sheet(L,4),[1,90])
if __name__=='__main__':
    from vid import view,normals
    L0=low(1500);I=[]
    for h,f in(('er',borik),('er',tymaq),('ata',qalpaq),('ul',taqiya),('ata',lambda q:saqal(q,'ata')),('batyr',lambda q:saqal(q,'batyr')),('qyz',lambda q:borik(q,plume=True)),('ata2',lambda q:saqal(q,'ata2'))):
        v=put(HH[h]['V'][SV],L0);V2=np.vstack([v,v*[-1,1,1]]);T2=np.vstack([L0[0],L0[0][:,::-1]+len(v)]);q=f(h);c=HH[h]['eye']['l']['c'];k=(HH[h]['top']-c[1])/.115;V_=np.vstack([V2,q['V']]);T_=np.vstack([T2,q['T']+len(V2)]);col=np.vstack([np.tile([.55,.38,.28],(len(V2),1)),np.where((q['mat']==9)[:,None]|(q['mat']==10)[:,None],[.20,.13,.09],np.where((q['mat']==11)[:,None],[.45,.44,.42],[.20,.25,.42]))]);T_=np.vstack([T_,T_[len(T2):,::-1]]);print(h,f.__name__,'граней',len(q['T']));N_=np.vstack([vnormals(V2,T2),q['N']]);I.append(view(V_,T_,(.42*k,c[1]+.06*k,c[2]+.95*k),(0,c[1]+.0*k,c[2]-.06*k),22,420,460,col=col,N=N_))
    show_(I,'/home/claude/adam/hats.jpg')
