# волосы девушек и девочек: прямой пробор, гладко зачёсано за уши, две косы на грудь; үкі, таяқ, найза, қалқан
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from bas_kiim import *;from buiym import SK_,ID,NM
from kozgal import NM as NM_
HT_=np.array([(a,b,c) for f in FQ for a,b,c in((f[0],f[1],f[2]),(f[0],f[2],f[3]))])
def nrm_(v):v=np.asarray(v,float);return v/np.linalg.norm(v,axis=-1,keepdims=True)
def slp(a,b,t):
    a=nrm_(a);b=nrm_(b);w=np.arccos(np.clip((a*b).sum(-1,keepdims=True),-1,1));s=np.maximum(np.sin(w),1e-6);return nrm_(np.sin((1-t)*w)/s*a+np.sin(t*w)/s*b)
def crown(h,lod=0,seed=3,n=None):
    """волосы от пробора к затылку: пряди идут по самому черепу"""
    rng=np.random.default_rng(seed);H=HH[h];s=Hat();e=H['eye']['l']['c'];k=(H['top']-e[1])/.115;C=np.array([0,e[1]+.040*k,e[2]-.088*k]);t=Tree(H['V'],HT_);n=n or(30,12)[lod];seg=(8,5)[lod];P=[];O=[];W=[]
    for g in(1,-1):
        for lay in(0,1)[:2 if lod==0 else 1]:
            for i in range(n):
                f=np.radians(20+158*(i+.5*lay+.3*rng.random())/n);d0=np.array([g*.035,np.sin(f),np.cos(f)]);u=np.clip((np.degrees(f)-84)/88,0,1);dm=np.array([g*(.080-.026*u),(-.004+.020*u),(-.012-.062*u)]);d1=np.array([g*(.052-.040*u),-.120+.010*u,-.070-.012*u]);T=np.linspace(0,1,seg)[:,None];D=slp(slp(d0[None],dm[None],T),slp(dm[None],d1[None],T),T);r,_,_,_=t.ray(np.tile(C,(seg,1)),D,.3);r=np.where(r>.25,.09*k,r)
                for _ in range(1):r[1:-1]=(r[:-2]+2*r[1:-1]+r[2:])/4
                q=np.linspace(0,1,seg);off=(.0030+.0035*lay+.0045*np.sin(np.pi*q)+.002*rng.random())*k;P.append(C+D*(r+off)[:,None]);O.append(D);W.append((.021 if lod==0 else .044)*k)
    P=np.array(P);O=np.array(O);tan=np.gradient(P,axis=1);ac=np.cross(tan,O).mean(1);W=np.array(W);s.strips(ribbons(P,W,W*.62,4+rng.integers(0,4,len(P)),ac,O,rng=rng,u1=.62),11,ao=.92,flex=.0);return s.out()
def ortim(cloth,sk,h,lod=0,back=False):
    """две косы через плечо на грудь, с серебряной подвеской (шолпы) на конце"""
    H=HH[h];e=H['eye']['l']['c'];piv=SK_['B'][sk]['piv'];k=piv[ID['calf_l']][1]/.49;kh=(H['top']-e[1])/.115;ny=piv[ID['neck']];V=[];T=[];tr=[]
    fg=pickle.load(open(f'/home/claude/adam/fg_{cloth}.pkl','rb'));r_=fg['lod'][0];aw=r_['W'][:,[i for i,n in enumerate(NM) if n[:4] in('uarm','larm','hand')]].sum(1);tt=r_['T'];t_=Tree(r_['V'],tt[(aw[tt]<.6).all(1)]);t_.nn=vnormals(r_['V'],r_['T']);tr.append(t_)
    def cast(o,d):
        r=1e9
        for t in tr:r=min(r,t.ray(np.array([o]),np.array([d]),1.)[0][0])
        return np.array(o)+np.array(d)*min(r,.9)
    s=Hat();Wt=[];from sdf import spl
    wy=fg['wy']
    for g in(1,-1):
        r0=.0125*k;P=[np.array([g*.044*kh,e[1]-.070*kh,e[2]-.146*kh]),np.array([g*.060*kh,ny[1]+.066*k,ny[2]-.016*k]),np.array([g*.070*k,ny[1]+.036*k,ny[2]+.008*k])]
        for x,z in((.080,.040),(.088,.074)):q=cast([g*x*k,ny[1]+.3,ny[2]+z*k],[0,-1.,0]);P.append(q+np.array([0,r0*.9,0]))
        for x,y in((.092,-.105),(.088,-.17),(.082,-.235),(.078,(wy-ny[1])/k+.03)):q=cast([g*x*k,ny[1]+y*k,.6],[0,0,-1.]);P.append(q+np.array([0,0,r0*.85]))
        Q=spl(np.array([np.r_[p,0] for p in P]),12 if lod==0 else 4)[:,:3];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];m=int(L[-1]/(.0085 if lod==0 else .030)/k);S=np.linspace(0,L[-1],m+1);Q=np.stack([np.interp(S,L,Q[:,c]) for c in range(3)],1)
        for _ in range(4):
            for q_ in tr:
                d_,i_,u_,v_=q_.near(Q);b_=q_.at(i_,u_,v_);n_=q_.at(i_,u_,v_,q_.nn);n_=nrm_(n_);s_=((Q-b_)*n_).sum(1);m_=(s_<r0*1.05)&(d_<.06*k)&(Q[:,1]<ny[1]+.05*k);Q[m_]+=n_[m_]*(r0*1.05-s_[m_])[:,None]
            Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
        d=nrm_(np.gradient(Q,axis=0));lk=S/(.030*k);u=np.linspace(0,1,len(S));R=r0*(1.05-.42*u)*(1+.10*np.abs(np.sin(np.pi*lk)));R[-1]*=.4;ref=np.array([0,0,1.]);sd=np.cross(d,ref);bad=np.linalg.norm(sd,axis=1)<.15;sd[bad]=np.cross(d[bad],[0,1.,0]);sd=nrm_(sd)
        for i in range(1,len(sd)):
            if sd[i]@sd[i-1]<0:sd[i]*=-1
            sd[i]=nrm_(sd[i-1]*.55+sd[i]*.45-d[i]*(d[i]@(sd[i-1]*.55+sd[i]*.45)))
        up=np.cross(sd,d);j=9 if lod==0 else 5;v=[];uv=[];nn=[];f=[]
        for i in range(len(Q)):
            for a in range(j+1):t=a/j*2*np.pi;n_=sd[i]*np.cos(t)*1.12+up[i]*np.sin(t)*.88;v.append(Q[i]+n_*R[i]);uv.append((a/j,min(7.99,lk[i]*.5)));nn.append(nrm_(n_))
        for i in range(len(Q)-1):
            for a in range(j):o=i*(j+1)+a;f+=[(o,o+1,o+j+2),(o,o+j+2,o+j+1)] if g>0 else [(o,o+1,o+j+2),(o,o+j+2,o+j+1)]
        v=np.array(v);f=np.array(f);nn=np.array(nn);c=np.cross(v[f[0][1]]-v[f[0][0]],v[f[0][2]]-v[f[0][0]])
        if c@nn[f[0][0]]<0:f=f[:,::-1]
        s.add(v,np.array(uv),f,19,1.,0,nn);yy=v[:,1];w=np.zeros((len(v),len(NM)));hd=ss(ny[1]+.012*k,ny[1]+.075*k,yy);lo=ss(ny[1]-.16*k,wy,yy);w[:,ID['head']]=hd;w[:,ID['spine2']]=(1-hd)*(1-lo);w[:,ID['spine1']]=(1-hd)*lo;Wt.append(w)
        if lod==0:
            # шолпы: три бляшки на конце
            p=Q[-1]
            for q in range(3):
                c=p+np.array([0,-(.006+.021*q)*k,.002]);n=14;a=np.linspace(0,2*np.pi,n,endpoint=False);rr=(.0095-.001*q)*k;vv=np.vstack([c+np.array([0,0,.0028*k]),c+np.c_[np.cos(a),np.sin(a),0*a]*rr]);ff=np.array([(0,1+i,1+(i+1)%n) for i in range(n)]);s.add(vv,np.c_[.5+.5*np.r_[0,np.cos(a)],.5+.5*np.r_[0,np.sin(a)]],ff,13,1.,0);w=np.zeros((len(vv),len(NM)));w[:,ID['spine1']]=1;Wt.append(w)
    o=s.out();o['W']=np.vstack(Wt);return o
def uki(h,lod=0,tall=.070,seed=5):
    """үкі: пучок совиных перьев на девичьей шапке"""
    rng=np.random.default_rng(seed);H=HH[h];s=Hat();e=H['eye']['l']['c'][1];k=(H['top']-e)/.115;cz=horizon(h,e+.09*k)[0];P=[];t=np.linspace(0,1,(6,4)[lod]);n=(11,6)[lod]
    for i in range(n):a=(rng.random()-.5)*1.7;b=(rng.random()-.5)*1.1;l=.8+.4*rng.random();q=np.c_[np.sin(a)*.050*t**1.3,.118*t*l*np.cos(a*.5),np.sin(b)*.044*t**1.3-.026*t*t]*k;P.append(q+np.array([0,H['top']+tall*k-.012*k,cz]))
    P=np.array(P);s.strips(ribbons(P,np.full(n,.016*k),np.full(n,.034*k),rng.integers(0,4,n),np.tile([1.,0,.35],(n,1)),np.tile([0,0,1.],(n,1)),rng=rng),16,ao=1.,flex=1.);return s.out()
# ---------- то, что держат: кость предмета (48-я), начало в кулаке, вверх — ось y
def rod(P,R,j,mat,uvy=1.):
    P=np.asarray(P,float);v=[];u=[];f=[];n=len(P)
    for i in range(n):
        for a in range(j+1):t=a/j*2*np.pi;v.append(P[i]+np.array([np.cos(t)*R[i],0,np.sin(t)*R[i]]));u.append((a/j,min(7.9,(P[i][1]-P[0][1])*uvy)))
    for i in range(n-1):
        for a in range(j):o=i*(j+1)+a;f+=[(o,o+j+1,o+j+2),(o,o+j+2,o+1)]
    return np.array(v),np.array(u),np.array(f),mat
def tayaq(lod=0,top=.30,down=.98):
    """посох старика: обкатанная палка с загнутой рукоятью"""
    s=Hat();rng=np.random.default_rng(2);y=np.linspace(-down,top,9 if lod==0 else 4);P=np.c_[.006*np.sin(y*5),y,.005*np.sin(y*7+1)];R=np.interp(y,[-down,0,top],[.011,.0135,.014]);v,u,f,m=rod(P,R,9 if lod==0 else 5,15,3.);s.add(v,u,f,m)
    q=np.linspace(0,1,6 if lod==0 else 3);c=P[-1]+np.c_[0*q,.030*np.sin(q*2.2),.052*q];w=np.interp(q,[0,.8,1],[.014,.013,.006]);V=[];U=[];F=[];j=9 if lod==0 else 5;d=nrm_(np.gradient(c,axis=0));sd=np.tile([1.,0,0],(len(c),1));up=np.cross(d,sd)
    for i in range(len(c)):
        for a in range(j+1):t=a/j*2*np.pi;V.append(c[i]+(sd[i]*np.cos(t)+up[i]*np.sin(t))*w[i]);U.append((a/j,3+q[i]*.2))
    for i in range(len(c)-1):
        for a in range(j):o=i*(j+1)+a;F+=[(o,o+j+1,o+j+2),(o,o+j+2,o+1)]
    s.add(np.array(V),np.array(U),np.array(F),15);return s.out()
def naiza(lod=0,up=1.05,down=1.22):
    """копьё: древко, гранёный наконечник, кисть конского волоса"""
    s=Hat();j=9 if lod==0 else 5;y=np.linspace(-down,up,7 if lod==0 else 3);v,u,f,m=rod(np.c_[0*y,y,0*y],np.interp(y,[-down,up],[.0150,.0125]),j,15,3.);s.add(v,u,f,m)
    Y=np.array([up-.05,up+.02,up+.03,up+.07,up+.13,up+.26]);R=np.array([.0165,.0165,.010,.021,.0165,.0008]);v,u,f,m=rod(np.c_[0*Y,Y,0*Y],R,4 if lod==0 else 4,13,2.);v[:,2]*=.55;s.add(v,u,f,13)
    n=(46,14)[lod];rng=np.random.default_rng(4);a=rng.random(n)*6.28;t=np.linspace(0,1,4);O=np.c_[np.cos(a),0*a,np.sin(a)];P=np.array([up-.02,])[None,:]*0;Q=np.zeros((n,4,3));Q[:,:,1]=up-.015-t[None]*(.20+.06*rng.random(n))[:,None];Q[:,:,0]=O[:,:1]*(.014+.034*np.sin(t*2.2))[None];Q[:,:,2]=O[:,2:]*(.014+.034*np.sin(t*2.2))[None];s.strips(ribbons(Q,np.full(n,.016),np.full(n,.020),4+rng.integers(0,4,n),np.cross(O,[0,1.,0]),O,rng=rng),20,flex=1.);return s.out()
def qalqan(lod=0,R=.27):
    """круглый кожаный щит с железным умбоном и бляхами; центр в кулаке, лицом вперёд (+z)"""
    s=Hat();n=36 if lod==0 else 14;r=np.array([0,.16,.20,.55,.90,.965,1.0,1.0])*R;z=np.array([.072,.062,.044,.034,.010,.012,.002,-.010]);A=np.linspace(0,2*np.pi,n+1);v=[];u=[];f=[]
    for i in range(len(r)):
        for a in A:v.append((np.cos(a)*r[i],np.sin(a)*r[i],z[i]+.055));u.append((.5+.5*np.cos(a)*r[i]/R*.98+1.,.5+.5*np.sin(a)*r[i]/R*.98))
    m=n+1
    for i in range(len(r)-1):
        for a in range(n):o=i*m+a;f+=[(o,o+m,o+m+1),(o,o+m+1,o+1)]
    s.add(np.array(v),np.array(u),np.array(f),21);b=np.array(v)[-m:];w=np.vstack([[0,0,.052],b]);s.add(w,np.tile([.5,.5],(len(w),1)),np.array([(0,1+(a+1)%m,1+a) for a in range(n)]),15,.5);return s.out()
if __name__=='__main__':
    from vid import view,sheet
    L0=low(1500);I=[]
    for h,sk,cl in(('kelin','f','koilek'),('qyz','k','koilek_k')):
        v=put(HH[h]['V'][SV],L0);V2=np.vstack([v,v*[-1,1,1]]);T2=np.vstack([L0[0],L0[0][:,::-1]+len(v)]);e=HH[h]['eye']['l']['c'];k=(HH[h]['top']-e[1])/.115;P=[(V2,T2,vnormals(V2,T2),(.55,.38,.28))]
        for q,c in((crown(h),(.06,.05,.045)),(ortim(cl,sk,h),(.08,.06,.05)),(uki(h),(.5,.45,.4))):P.append((q['V'],np.vstack([q['T'],q['T'][:,::-1]]),q['N'],c))
        d=pickle.load(open(f'kz_{cl}.pkl','rb'));P.append((d['V'],d['T'],vnormals(d['V'],d['T']),(.15,.2,.4)));d=pickle.load(open(f'tk_{cl}.pkl','rb'));Tq=tris([tuple(f) for f in d['F']]);P.append((d['V'],Tq,vnormals(d['V'],Tq),(.5,.2,.2)));A=[];TT=[];o=0
        for V,T,N,c in P:TT.append(T+o);o+=len(V)
        for a in(15,80,170):
            z=np.radians(a);I.append(view(np.vstack([p[0] for p in P]),np.vstack(TT),(np.sin(z)*1.25,e[1]+.05,e[2]*0+np.cos(z)*1.25),(0,e[1]-.13*k,0),26,460,560,col=np.vstack([np.tile(p[3],(len(p[0]),1)) for p in P]),N=np.vstack([p[2] for p in P])))
    cv2.imwrite('/home/claude/adam/pre/shash.jpg',sheet(I,6),[1,88])
