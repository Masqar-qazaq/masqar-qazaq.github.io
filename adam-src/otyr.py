# сидячие позы: малдас құрып, на пятках, на коленях — туловище стоит на месте, складываются ноги, пол поднимается. Здесь только кости (numpy), без Blender и numba
import sys;sys.path.insert(0,'/home/claude/adam')
from tulga import *
from kozgal import NM,PA,ID,MH
import pickle
def frame(a,h):
    # оси: вдоль кости, ось сустава, их произведение
    a=np.array(a,float);a/=np.linalg.norm(a);h=np.array(h,float);h=h-a*(h@a);h/=np.linalg.norm(h);return np.stack([a,h,np.cross(a,h)],1)
unit=lambda v:np.array(v,float)/np.linalg.norm(v)
# путь ноги: (доля пути, бедро, голень, подъём стопы в градусах); s=1 — левая, x наружу
def path(kind,fr):
    # fr: 1 — эта голень впереди (малдас)
    if kind=='malda':
        e=((.67,-.03,.742),(-.985,-.10,.115 if fr else -.21),58 if fr else 74)
        return[(0,(.05,-1,0),(.05,-1,-.05),0),(.30,(.45,-.62,.62),(.10,-1,-.10),8),(.60,(.66,-.16,.73),(-.30,-.92,.16 if fr else -.16),30),(.85,(.67,-.05,.74),(-.90,-.34,.13 if fr else -.20),50),(1,)+e]
    if kind=='tize':return[(0,(.05,-1,0),(.05,-1,-.05),0),(.35,(.16,-.86,.42),(.02,-.55,-.84),30),(.70,(.25,-.60,.76),(-.02,-.12,-1),66),(1,(.262,-.40,.878),(-.045,-.012,-1),80)]
    if kind=='tik':return[(0,(.05,-1,0),(.05,-1,-.05),0),(.5,(.08,-1,.10),(.02,-.60,-.80),40),(1,(.095,-1,.075),(-.03,-.03,-1),80)]
def at(P,t):
    for a,b in zip(P[:-1],P[1:]):
        if t<=b[0]+1e-9:
            u=(t-a[0])/(b[0]-a[0]);u=u*u*(3-2*u);return[unit(unit(x)*(1-u)+unit(y)*u) for x,y in zip(a[1:3],b[1:3])]+[a[3]+(b[3]-a[3])*u]
def scaled(R,t):
    c=np.clip((np.trace(R)-1)/2,-1,1);a=np.arccos(c);return np.eye(3) if a<1e-6 else rot([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]],a*t)
def pose(V,kind,t=1.,arms=True):
    """G костей для доли пути t; V — тело в исходной позе (руки в стороны)"""
    H,T=heads(V);G=stance(V,t=t);D=np.radians
    for s,sg in(('l',1),('r',-1)):
        m=np.array([sg,1,1.]);d,c,fl=at(path(kind,s=='l'),t);d=d*m;c=c*m;h0=np.array([1.,0,0]);d0=H['calf_'+s]-H['thigh_'+s];c0=H['foot_'+s]-H['calf_'+s]
        h1=np.cross(d,c);h1/=np.linalg.norm(h1);Rt=frame(d,h1)@frame(d0,h0).T;Rc=frame(c,h1)@frame(c0,h0).T;G['thigh_'+s]=Rt;G['calf_'+s]=Rc;G['foot_'+s]=rot(h1,D(fl))@Rc
        if arms:
            # руки перед собой, локти согнуты: в этой позе рукав и ложится складками
            u=H['lowerarm_'+s]-H['upperarm_'+s];f=H['hand_'+s]-H['lowerarm_'+s];w=unit([sg*.30,-.93,.22]);g=unit([-sg*.10,-.20,.97]);Ru=between(u,w);Rf=between(Ru@f,g)@Ru;S_=stance(V)
            Hs=S_['hand_'+s]@S_['lowerarm_'+s].T;G['upperarm_'+s]=scaled(Ru,t);G['lowerarm_'+s]=scaled(Rf,t);ha=Hs@Rf;G['hand_'+s]=scaled(ha,t)
            for n in('index','middle','ring','pinky','thumb'):
                for q in(1,2,3):b=f'{n}_0{q}_{s}';G[b]=scaled(S_[b]@S_['hand_'+s].T@ha,t)
    return G
def src(n):
    b=n[:-2] if n[-2:] in('_l','_r') else n;return MH[b]+(n[-2:] if n[-2:] in('_l','_r') else '')
def legw27(X,sd,piv,k):
    ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    y=X[:,1]/k;n=len(X);w=np.zeros((n,len(NM)));kn=ss(.56,.42,y);an=ss(.115,.050,y);hp=ss(.80,.92,y);q=1-hp*.6;w[:,ID['pelvis']]=hp*.6;w[:,ID['thigh_'+sd]]=q*(1-kn);w[:,ID['calf_'+sd]]=q*kn*(1-an);w[:,ID['foot_'+sd]]=q*an;return w
def lbs27(X,W,M):
    H=np.c_[X,np.ones(len(X))];o=np.zeros_like(X)
    for j in range(len(NM)):
        if W[:,j].max()>0:o+=W[:,j:j+1]*(H@M[j].T)[:,:3]
    return o
def seat(sk,V,kind,t=1.,boots=None,**k):
    """тело в позе: точки, матрицы «стойка -> поза» для 27 костей, суставы, сапоги и штаны"""
    SB=pickle.load(open('/home/claude/adam/suyek.pkl','rb'))['B'][sk];M,P,R=place(V,pose(V,kind,t,**k));Q=lbs(V,M);rel=np.array([M[src(n)]@np.linalg.inv(SB['M'][n]) for n in NM]);piv=np.array([P[src(n)] for n in NM]);kk=SB['piv'][ID['calf_l']][1]/.49;B=[]
    for X,sd in boots or[]:B.append(lbs27(X,legw27(X,sd,SB['piv'],kk),rel))
    return Q,rel,piv,B,{n:M[src(n)] for n in NM}
