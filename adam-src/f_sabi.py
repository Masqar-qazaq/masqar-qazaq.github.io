# одёжка малыша: рубашка, штаны, бархатный камзол; ткань — tik_n.py. Босой: ступни рисуются вместе с кистями
from kur import *
def load(n):
    d=pickle.load(open(f'/home/claude/adam/tk_{n}.pkl','rb'));m=dict(d['m']);m['at']={k:(np.asarray(v)/2 if k in('edge','along','step','arc','y') else np.asarray(v)) for k,v in m['at'].items()};return dict(d,m=m)
def tart(V,a,b,k,on,w=.02):
    """вытянуть или укоротить рукав и штанину вдоль кости от a к b: k — во сколько раз"""
    L=np.linalg.norm(b-a);d=(b-a)/L;t=(V-a)@d;q=np.maximum(0,t)*on;V=V.copy();V+=d*(q*(k-1))[:,None];return V
def sabi(name='sabi',S=1024,kz=True):
    sk='n';d=load('jeide_n');e=load('shalbar_n');T=tris([tuple(f) for f in d['F']]);m=d['m'];piv=SK_['B'][sk]['piv'];V=d['V'];ar=np.ravel(m['at']['arm'])>.5
    for s_,g in(('l',1),('r',-1)):V=tart(V,piv[ID['larm_'+s_]],piv[ID['hand_'+s_]],1.34,(ar&(V[:,0]*g>0)).astype(float))
    d['V']=V;kk=.56;wy=m['wy'];cz=float(piv[ID['spine1']][2]);PV=e['V']
    for s_,g in(('l',1),('r',-1)):PV=tart(PV,piv[ID['calf_'+s_]],piv[ID['foot_'+s_]],.80,(PV[:,0]*g>0).astype(float))
    PT=tris([tuple(f) for f in e['F']]);N=vnormals(V,T)
    VT=Tree(V,T);PV=under(PV,VT,.008,.05,N);pe,pa=edgeat(PV,PT);ve,_=edgeat(V,T);P=[]
    # рубашка, камзол и верх штанов держатся за тело одинаково: одно не прорезает другое, как бы малыш ни сел
    body=lambda X:bodyw(sk,X,only=lambda V_,W_:W_[:,NOH].sum(1)<.5);w0=body(V);FO=[ID[n+s_] for n in('larm','hand') for s_ in('_l','_r')];UA=[ID[n+s_] for n in('uarm',) for s_ in('_l','_r')];LG=[ID['pelvis'],ID['spine1']]+[ID[n+s_] for n in('thigh','calf','foot','toe') for s_ in('_l','_r')]
    # бок рубашки не держится за руку, рукав — за бок: в покое рука висит рядом, и ближайшая точка тела обманывает
    nt=~ar;a=w0[:,FO].sum(1)*nt;w0[:,FO]*=(~nt)[:,None];w0[:,ID['spine1']]+=a;lo_=ss(piv[ID['uarm_l']][1]-.012,piv[ID['uarm_l']][1]-.050,V[:,1])*nt;a=w0[:,UA].sum(1)*lo_;w0[:,UA]*=(1-lo_)[:,None];w0[:,ID['spine2']]+=a;a=w0[:,LG].sum(1)*ar;w0[:,LG]*=(~ar)[:,None];g_=V[:,0]>0
    for q_,n_ in((g_,'uarm_l'),(~g_,'uarm_r')):w0[q_,ID[n_]]+=a[q_]
    # рукав целиком на руке уже от плеча: иначе под мышкой тянутся лоскуты, когда малыша ведут за поднятые ручки
    X0=np.asarray(d['V0'])
    for (c_,u_),g1,sd in zip(armplanes(sk),(1,-1),'lr'):
        q_=(X0[:,0]*g1>0)&ar;t_=(X0-c_)@u_;f_=ss(.004,.030,t_)*q_;keep=[ID[n+'_'+sd] for n in('uarm','larm','hand')];oth=[i for i in range(w0.shape[1]) if i not in keep];a=w0[:,oth].sum(1)*f_;w0[:,oth]*=(1-f_)[:,None];w0[:,ID['uarm_'+sd]]+=a
    # подмышка — широкий клин: вес руки сходит на нет плавно, и при поднятой ручке ткань тянется складкой, а не лоскутами
    from scipy.spatial import cKDTree
    bd=np.unique(T[(ar[T].any(1))&(~ar[T].all(1))]);ds,_=cKDTree(X0[bd]).query(X0);Wv=smoothw(V,T,smoothw(V,T,w0,110,mask=np.exp(-(ds/.030)**2)),10);Wp=smoothw(PV,PT,body(PV),16)
    # рукава и стан — отдельными кусками: в покое рукав лежит на боку, и лёгкая сетка их склеивала
    def part(q):u,i=np.unique(T[q],return_inverse=True);return u,i.reshape(-1,3),Tree(V[u],i.reshape(-1,3))
    big=ar.copy()
    for _ in range(3):big[T[big[T].any(1)]]=1 # рукав заходит под стан: шов не зияет
    fa=ar[T].all(1);uA,TA,trA=part(big[T].all(1));uB,TB,trB=part(~fa);at_=lambda u:{k:np.asarray(v)[u] for k,v in m['at'].items()}
    def by(tr,u):
        def f(X):_,i_,u_,v_=tr.near(X);w=tr.at(i_,u_,v_,Wv[u]);return w/w.sum(1)[:,None]
        return f
    wsl=by(trA,uA);wsh=by(trB,uB)
    PTr=Tree(PV,PT);top=m['hem']
    def wpa(X):_,i_,u_,v_=PTr.near(X);w=PTr.at(i_,u_,v_,Wp);q=ss(top-.010,top+.030,X[:,1])[:,None];w=w*(1-q)+wsh(X)*q;return w/w.sum(1)[:,None]
    def fsh(X,G,A):h,M,O=trims(A,X,G,.020*kk,scale=.055*kk);return h,M*.0+M*(A['edge']<.012),O
    def fpa(X,G,A):
        h=(noise3(X*np.array([1,.5,1]),60,8)-.5)*.0022+(noise3(X,150,4)-.5)*.0006;q=A['edge'];h+=.0010*np.exp(-((q-.006)/.0012)**2);return h,np.zeros(len(X)),np.ones(len(X))
    P.append(dict(n='robe',hV=V[uB],hT=TB,lo=light(V[uB],TB,1000,300),k=1.,mat=0,at=at_(uB),V0=np.asarray(d['V0'])[uB],w=wsh,fine=fsh,lift=.6));P.append(dict(n='slv',hV=V[uA],hT=TA,lo=light(V[uA],TA,900,280),k=1.,mat=0,at=at_(uA),V0=np.asarray(d['V0'])[uA],w=wsl,fine=fsh,lift=.35))
    if kz:
        dd=dict(d,m=dict(m,ny=np.ravel(m['ny'])));r=vest(dd,sk,kk,wy-.060,off=.011,vn=(.040,.16),open_=.045,arm=.004,armr=.100);kt=Tree(r['V'],r['T']);kn=vnormals(r['V'],r['T']);x0=np.asarray(d['V0']);D=under(V[uB],kt,.0055,.03,kn);P[0]['hV']=D;dt=Tree(D,TB);x0=x0[uB];ar_=ar[uB];tm=((~ar_)&((np.abs(x0[:,0])<.045)|(x0[:,1]<piv[ID['uarm_l']][1]-.075))).astype(float);o=[]
        for q0 in light(D,TB,1000,300):_,i_,u_,v_=dt.near(q0[0]);o.append(hide(*q0,kt,r['at']['edge'],kk,.030,.05,extra=dt.at(i_,u_,v_,tm[:,None])[:,0]>.5))
        P[0]['lo']=o;VA=V[uA].copy();rg=~ar[uA];VA[rg]=under(VA[rg],kt,.0050,.03,kn);P[1]['hV']=VA;P[1]['lo']=light(VA,TA,900,280) # край рукава прячем под камзол
        def fve(X,G,A):h,M,O=trims(A,X,G,.026*kk,scale=.062*kk);return h,M,O
        P.append(dict(n='vest',hV=r['V'],hT=r['T'],lo=light(r['V'],r['T'],900,260),k=1.1,mat=1,at=r['at'],w=wsh,fine=fve))
    P.append(dict(n='pants',hV=PV,hT=PT,lo=[hide(*q,VT,ve,1.,.016,.05) for q in light(PV,PT,1700,520)],k=.9,mat=5,at=dict(edge=pe),V0=e['V0'],w=wpa,fine=fpa));o=figure(name,sk,P,wy,m['hem'],cz,S,cloth='jeide_n')
    p=f'/home/claude/adam/fg_{name}.pkl';q=pickle.load(open(p,'rb'));q['floor']=0.;q['kind']='sabi';pickle.dump(q,open(p,'wb'));return o
if __name__=='__main__':sabi()
