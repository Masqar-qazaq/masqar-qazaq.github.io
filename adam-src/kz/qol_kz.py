# кисть, которая держит повод, — для вида глазами всадника (Арсен 02.01.2027: «в руках поводья»).
# У людей аула пальцы гнутся двумя суставами все вместе; здесь лепим кулак по всем пятнадцати суставам MakeHuman
import numpy as np,numba,sys;sys.path[:0]=['/home/claude/adam','/home/claude/folk/bpy']
import numpy as np,pickle
from tulga import *
from kozgal import NM,PA,ID
S_=pickle.load(open('/home/claude/adam/suyek.pkl','rb'));B_=S_['B']['m'];V0_=B_['V0']
import qol
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
import importlib
def stance_():
    import otyr;return otyr.stance(V0_)
# сгибы: основание пальца, середина, кончик; отвод в сторону — градусы
BEND=dict(index=(58,92,46,-2),middle=(70,96,50,0),ring=(78,98,52,3),pinky=(84,92,50,7))
# большой палец: куда смотрят три его кости, в осях кисти: f — вперёд, n — из ладони, t — вверх, к большому пальцу
THUMB=((.72,.62,.30),(.91,.06,.20),(.78,-.58,-.20))
def fist(bend=BEND,thumb=THUMB,G=None):
    G=dict(G or stance_());M,P,R=place(V0_,G);H,_=heads(V0_);w=P['hand_l'];f=nrm(P['middle_01_l']-w);t=P['index_01_l']-P['pinky_01_l'];t=nrm(t-f*(t@f));n=np.cross(f,t) # левая рука: из ладони
    if (P['thumb_02_l']-w)@n<0:n=-n
    D=np.radians
    for k,(a,b,c,s) in bend.items():
        d=nrm(P[k+'_02_l']-P[k+'_01_l']);ax=nrm(np.cross(d,n));sp=rot(n,D(s)*(1 if np.cross(n,f)@t>0 else -1));R1=rot(ax,D(a))@sp@R['hand_l'];G[k+'_01_l']=R1;R2=rot(ax,D(a+b))@sp@R['hand_l'];G[k+'_02_l']=R2;G[k+'_03_l']=rot(ax,D(a+b+c))@sp@R['hand_l']
    Hh=H;pr=np.eye(3)
    for k,(nm,nx) in enumerate((('thumb_01_l','thumb_02_l'),('thumb_02_l','thumb_03_l'),('thumb_03_l',None))):
        if nx:d0=nrm(Hh[nx]-Hh[nm])
        else:
            T=heads(V0_)[1];d0=nrm(T[nm]-Hh[nm])
        c=thumb[k];tg=nrm(f*c[0]+n*c[1]+t*c[2]);cur=R['hand_l']@d0;G[nm]=between(cur,tg)@R['hand_l']
    M2,P2,_=place(V0_,G);return lbs(V0_,M2),P2,dict(f=f,n=n,t=t,w=w)
def normals(V,T):
    N=np.zeros_like(V);a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];fn=np.cross(b-a,c-a)
    for k in range(3):np.add.at(N,T[:,k],fn)
    return nrm(N)
F4=[f for f in S_['F']]
TR=np.array([t for f in F4 for t in ([(f[0],f[1],f[2]),(f[0],f[2],f[3])] if len(f)==4 else [tuple(f)])])
if __name__=='__main__':
    V,P,A=fist();print({k:v.round(3).tolist() for k,v in A.items()});N=normals(V,TR);pickle.dump(dict(V=V,P=P,A=A,N=N),open('/home/claude/adam/kz/fist.pkl','wb'))
