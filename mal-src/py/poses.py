# позы, которых нет в 0 A.D.: пасётся, копытит снег (тебін), сосёт мать. Углы ищет решатель: копыта на земле, морда у травы
from rig import *
from scipy.optimize import least_squares
class Poser:
    def __init__(s,r,base):
        s.r=r;s.q0,s.r0=base;s.id=r.id
    def fk(s,q,t):
        G,O,S=s.r.fk(q,t);return lambda j,p:O[s.id[j]]+G[s.id[j]]@(np.array(p,float)-s.r.pivot[s.id[j]]),G
    def solve(s,free,targets,x0=None,reg=.05,shift=False,start=None,lim=None):
        """free: [(кость, ось 'x'|'y'|'z')], targets: f(точка, G) → невязки; возвращает повороты и сдвиг"""
        q0,r0=start or (s.q0,s.r0);n=len(free);ax={'x':rx,'y':ry,'z':rz}
        def pose(v):
            q=np.array(q0);t=np.array(r0,float)
            for (b,a),x in zip(free,v):i=s.id[b];q[i]=qm(q[i],ax[a](x))
            if shift:t=t+v[n:n+3]
            return q,t
        def res(v):
            q,t=pose(v);at,G=s.fk(q,t);return np.r_[np.concatenate([np.atleast_1d(x) for x in targets(at,G)]),reg*np.array(v[:n]),*( [v[n:n+3]*.3] if shift else [])]
        v0=np.zeros(n+(3 if shift else 0)) if x0 is None else x0;lo=np.full(len(v0),-2.6);hi=np.full(len(v0),2.6)
        for k,(b,a) in enumerate(free):
            if lim and b in lim:lo[k],hi[k]=lim[b]
        o=least_squares(res,np.clip(v0,lo+1e-3,hi-1e-3),bounds=(lo,hi));q,t=pose(o.x);return q,t,o
def pitch(G,j,r):
    """наклон кости вокруг боковой оси: 0 — как в покое, плюс — носом вниз"""
    f=G[r.id[j]]@np.array([0,0,1.]);return np.arctan2(-f[1],f[2])
H='Horse_'
def leg(side,back=False):return [H+x+'_'+side for x in (('upperarm','Arm','Forearm','Hand','Hoof') if not back else ('Thigh','Leg','Shin','Foot','Hoof_back'))]
SOLE={'L':[.127,0,.60],'R':[-.127,0,.60]};SOLB={'L':[.122,0,-.55],'R':[-.122,0,-.55]}
MUZ=[0,1.405,1.385] # нижняя губа
def horse_poses(r):
    st=r.clip('animation/quadraped/pony_idle_a.dae',times=[0.]);base=(st['Q'][0],st['R'][0]);p=Poser(r,base);at,G=p.fk(*base);out={'stand':base}
    s0={k:at(leg(k)[4],SOLE[k]) for k in 'LR'};b0={k:at(leg(k,1)[4],SOLB[k]) for k in 'LR'}
    print('копыта стоя',{k:v.round(3).tolist() for k,v in s0.items()},{k:v.round(3).tolist() for k,v in b0.items()},'губа',at(H+'Head',MUZ).round(2),'наклон головы',np.degrees(pitch(G,H+'Head',r)).round(0))
    neck=[(H+'Spine_2','x'),(H+'Neck','x'),(H+'Neck_1','x'),(H+'Neck_2','x'),(H+'Head','x')]
    def graze(fL,fR,name,low=.03,turn=0):
        fr=[(b,'x') for k in 'LR' for b in leg(k)]+[(b,'x') for k in 'LR' for b in leg(k,1)];free=neck+fr+[(H+'Spine','x')]
        if turn:free+=[(H+'Neck','y'),(H+'Neck_1','y'),(H+'Neck_2','y')]
        def T(at,G):
            e=[];
            for k,f in(('L',fL),('R',fR)):
                h=at(leg(k)[4],SOLE[k]);e+=[(h-np.array([s0[k][0],0,s0[k][2]+f]))*6,(at(leg(k)[4],np.array(SOLE[k])+[0,0,-.10])[1])*4]
                h=at(leg(k,1)[4],SOLB[k]);e+=[(h-np.array([b0[k][0],0,b0[k][2]]))*6,(at(leg(k,1)[4],np.array(SOLB[k])+[0,0,-.10])[1])*4]
            m=at(H+'Head',MUZ);e+=[[(m[1]-low)*5]];
            if turn:e+=[[(m[0]-turn)*3]]
            hp=pitch(G,H+'Head',r);e+=[[(hp-1.02)*.35]] # морда почти отвесно
            return e
        lim={leg(k)[2]:(-.05,2.) for k in 'LR'}
        q,t,o=p.solve(free,T,reg=.06,shift=True);at,G=p.fk(q,t);print(name,'невязка',round(o.cost,4),'губа',at(H+'Head',MUZ).round(3),'голова',np.degrees(pitch(G,H+'Head',r)).round(0),'сдвиг',(t-base[1]).round(3),'шея',np.degrees(o.x[:5]).round(0));out[name]=(q,t);return q,t
    graze(.0,-.0,'graze');graze(.20,-.14,'grazeL');graze(-.14,.20,'grazeR')
    # тебін: левая передняя бьёт и скребёт, голова низко смотрит на копыто
    gq,gt=graze(.0,-.05,'paw0',low=.34);paw=[]
    path=[(.00,.000,0),(-.10,.03,.25),(-.04,.16,.95),(.14,.24,1.05),(.30,.19,.60),(.36,.06,.15),(.33,.0,.0),(.22,-.02,.05),(.08,-.03,.10),(-.06,-.01,.20)] # вперёд, вверх, загиб копыта
    x0=None
    for z,y,c in path:
        free=[(b,'x') for b in leg('L')]
        def T(at,G):
            h=at(leg('L')[4],SOLE['L']);hp=pitch(G,leg('L')[4],r);return[(h[1:]-np.array([y,s0['L'][2]+z]))*6,[(hp-c*.9)*.25]]
        q,t,o=p.solve(free,T,x0=x0,reg=.03,start=(gq,gt),lim={leg('L')[2]:(-.05,2.2)});x0=o.x;paw.append(q);at,G=p.fk(q,t)
        if o.cost>.01:print('  удар',z,y,'невязка',round(o.cost,3),np.degrees(o.x).round(0),at(leg('L')[4],SOLE['L']).round(2))
    out['paw']=(np.array(paw),gt)
    return out,base
K_='Camelus_'
def camel_poses(r):
    st=r.clip('animation/quadraped/camel_idle_01.dae',times=[0.]);base=(st['Q'][0],st['R'][0]);p=Poser(r,base);at,G=p.fk(*base);out={'stand':base};H_=K_+'Head';M=[0,1.86,1.58]
    print('верблюд стоя: губа',at(H_,M).round(2),'наклон',np.degrees(pitch(G,H_,r)).round(0))
    neck=[(K_+'Spine2','x'),(K_+'Neck_01','x'),(K_+'Neck_03','x'),(K_+'Neck_04','x'),(H_,'x')]
    for name,low,hp0,w in(('graze',.05,.95,.10),('browse',.62,.62,.10)):
        def T(at,G):
            m=at(H_,M);j=at(K_+'Neck_04',r.pivot[r.id[K_+'Neck_04']]);return[[(m[1]-low)*6],[(pitch(G,H_,r)-hp0)*.5],[max(0,.16-j[1])*8]]
        q,t,o=p.solve(neck,T,reg=w,lim={K_+'Spine2':(-.1,.30)});at,G=p.fk(q,t);print(name,'невязка',round(o.cost,4),'губа',at(H_,M).round(2),'голова',np.degrees(pitch(G,H_,r)).round(0),'шея',np.degrees(o.x).round(0));out[name]=(q,t)
    return out,base
if __name__=='__main__':
    r=pony();o,b=horse_poses(r);camel_poses(camel())
