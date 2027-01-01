# скелеты трёх тел (мужчина, женщина, ребёнок) в позе покоя и веса 27 костей — для выпечки и движений
from kiim import *;from tik import BODY;from kozgal import NM,PA,MH,ID;import pickle
def src(n):
    b=n[:-2] if n[-2:] in('_l','_r') else n;return MH[b]+(n[-2:] if n[-2:] in('_l','_r') else '')
def of(b):
    # каждая из 53 костей -> наша
    s=b[-2:] if b[-2:] in('_l','_r') else '';c=b[:-2] if s else b
    if c in('Root','pelvis'):return 'pelvis'
    if c=='spine_01':return 'spine1'
    if c in('spine_02','spine_03'):return 'spine2'
    if c=='neck_01':return 'neck'
    if c=='head':return 'head'
    return {'clavicle':'clav','upperarm':'uarm','lowerarm':'larm','hand':'hand','thigh':'thigh','calf':'calf','foot':'foot','ball':'toe'}.get(c,'th' if c.startswith('thumb') else 'fa' if c.endswith('01') else 'fb')+s
W27=np.zeros((len(V0),len(NM)))
for j,b in enumerate(BN):W27[:,ID[of(b)]]+=WT[:,j]
if __name__=='__main__':
    out={}
    for k,f in BODY.items():
        V=f();M,P,R=place(V,stance(V));Q=lbs(V,M);b=ids('body');g=Q[b][:,1].min();piv=np.array([P[src(n)] for n in NM]);print(k,'низ',round(float(g),4),'рост',round(float(Q[b][:,1].max()),3),{n:piv[ID[n]].round(3).tolist() for n in('pelvis','spine2','neck','head','uarm_l','larm_l','hand_l','thigh_l','calf_l','foot_l','toe_l')})
        out[k]=dict(piv=piv,V=Q,V0=V,W=W27,M={n:M[src(n)] for n in NM})
    F=[f for f,g in zip(FACES,FG) if g=='body'];FU_=[u for u,g in zip(FUV,FG) if g=='body'];pickle.dump(dict(B=out,F=F,FU=FU_,UV=UV0,body=ids('body')),open('/home/claude/adam/suyek.pkl','wb'))
