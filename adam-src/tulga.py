# скелет и поза: все 53 кости MakeHuman для лепки, из них потом сводим 27 для телефона
from mh import *
BN=list(W.keys());PAR={b:RIG.get('bones',RIG)[b]['parent'] or None for b in BN};PAR['Root']=None
WT=np.zeros((len(V0),len(BN)))
for j,b in enumerate(BN):
    for i,x in W[b]:WT[i,j]+=x
WT/=np.maximum(WT.sum(1,keepdims=True),1e-9)
def _cube(V,q):
    if q.get('strategy')=='CUBE' or 'cube_name' in q:return V[ids(q['cube_name'])].mean(0)
    if q.get('strategy')=='MEAN':return V[q['vertex_indices']].mean(0)
    if q.get('strategy')=='VERTEX':return V[q['vertex_index']]
    if q.get('strategy')=='XYZ':
        i=q['vertex_indices'];return np.array([V[i[0]][0],V[i[1]][1],V[i[2]][2]])
    raise ValueError(q)
def heads(V):
    R=RIG.get('bones',RIG);return {b:_cube(V,R[b]['head']) for b in BN},{b:_cube(V,R[b]['tail']) for b in BN}
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);c,s=np.cos(a),np.sin(a);x,y,z=ax;C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def between(a,b):
    a=np.array(a,float);b=np.array(b,float);a/=np.linalg.norm(a);b/=np.linalg.norm(b);v=np.cross(a,b);s=np.linalg.norm(v);c=a@b
    return np.eye(3) if s<1e-8 else rot(v,np.arctan2(s,c))
ORDER=[]
def _o(b):
    if b in ORDER:return
    if PAR[b]:_o(PAR[b])
    ORDER.append(b)
for b in BN:_o(b)
def place(V,G):
    # G: кость -> полный поворот относительно исходной позы; у не названных — как у родителя. Вернёт матрицы 4×4
    H,_=heads(V);R={};P={};M={}
    for b in ORDER:
        p=PAR[b];R[b]=G[b] if b in G else(R[p] if p else np.eye(3));P[b]=P[p]+R[p]@(H[b]-H[p]) if p else H[b]+G.get('move',np.zeros(3));m=np.eye(4);m[:3,:3]=R[b];m[:3,3]=P[b]-R[b]@H[b];M[b]=m
    return M,P,R
def lbs(V,M):
    H=np.c_[V,np.ones(len(V))];out=np.zeros_like(V)
    for j,b in enumerate(BN):
        w=WT[:,j]
        if w.max()>0:out+=w[:,None]*(H@M[b].T)[:,:3]
    k=WT.sum(1)<.5;out[k]=V[k];return out
def stance(V,arm=18,elbow=16,fwd=4,twist=0,leg=4,curl=(.20,.36,.28),t=1.):
    # стоит: руки опущены и чуть отведены (arm — градусы от вертикали), локоть чуть согнут, пальцы расслаблены. t — доля пути от исходной позы
    H,T=heads(V);G={};D=np.radians
    for s,sg in(('l',1),('r',-1)):
        u=H['lowerarm_'+s]-H['upperarm_'+s];f=H['hand_'+s]-H['lowerarm_'+s];a=D(arm)
        w=np.array([sg*np.sin(a),-np.cos(a),np.sin(D(fwd))]);Ru=between(u,w);g=np.array([sg*np.sin(D(arm-elbow*.35)),-np.cos(D(elbow)),np.sin(D(elbow+fwd))]);Rf=between(Ru@f,g)@Ru
        G['clavicle_'+s]=rot([0,0,1],sg*D(-3.));G['upperarm_'+s]=Ru;G['lowerarm_'+s]=Rf
        # кисть ладонью к бедру: крутим вокруг предплечья
        k=G['lowerarm_'+s]@(T['hand_'+s]-H['hand_'+s]);ax=g/np.linalg.norm(g);G['hand_'+s]=rot(ax,sg*D(twist))@Rf
        ha=G['hand_'+s];side=ha@(H['index_01_'+s]-H['pinky_01_'+s]);side/=np.linalg.norm(side)
        for n in('index','middle','ring','pinky'):
            x=1+dict(index=-.25,middle=0,ring=.12,pinky=.2)[n];c=0
            for q in(1,2,3):c+=curl[q-1]*x;G[f'{n}_0{q}_{s}']=rot(side,-c*1. if s=='l' else c)@ha
        for q in(1,2,3):G[f'thumb_0{q}_{s}']=rot(k,sg*(.30 if q==1 else .36))@ha
        h,q=H['thigh_'+s],H['calf_'+s];d=q-h;w=np.array([sg*np.sin(D(leg)),-np.cos(D(leg)),d[2]/np.linalg.norm(d)]);Rt=between(d,w);G['thigh_'+s]=Rt;e=H['foot_'+s]-q;G['calf_'+s]=between(Rt@e,[sg*np.sin(D(leg*.6)),-1,-.02])@Rt;G['foot_'+s]=rot([0,1,0],sg*D(8))
    if t<1:
        for b in G:
            R=G[b];c=np.clip((np.trace(R)-1)/2,-1,1);a=np.arccos(c)
            if a>1e-6:G[b]=rot([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]],a*t)
    return G
def ground(P,V):return V-np.array([0,V[ids('body')][:,1].min(),0])
