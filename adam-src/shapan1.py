# проба: шапан мужчины
from kiim import *;import pickle
bpy.ops.wm.read_factory_settings(use_empty=True)
V=shape({'asian-male-young':1,'universal-male-young-averagemuscle-averageweight':1});V*=1.72/1.63
H,T=heads(V);q0=lbs(V,place(V,{})[0]);t0=time.time()
wy=H['spine_01'][1]+.03;hem=.30;sh=H['upperarm_l'];print('пояс',round(wy,3),'плечо',sh.round(3))
tor=lambda p:(np.abs(p[:,0])<.21)
body=V[ids('body')];arm=WT[:,[j for j,b in enumerate(BN) if b.startswith(('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))]].sum(1)[ids('body')];trunk=body[arm<.5]
L=[]
for y,e in((hem,.0),(.55,.0),(.80,.055),(H['thigh_l'][1]+.02,.052),(wy-.06,.050),(wy,.048),(wy+.12,.050),(wy+.24,.050),(sh[1]-.03,.045)):
    c,A_,R=section(trunk,max(y,.80));rx=R[abs(np.abs(A_)-np.pi/2)<.3].max()+e;rz=(R[np.abs(A_)<.3].max()+R[np.abs(A_)>np.pi-.3].max())/2+e
    if y<.8:k=(.8-y)/.5;rx=rx+.055+.10*k;rz=rz+.055+.13*k
    L.append((y,rx,rz,0,c[1]))
L.append((sh[1]+.045,abs(sh[0])+.01,.085,0,L[-1][4]-.01));L.append((H['neck_01'][1]+.012,.072,.078,0,H['neck_01'][2]+.012))
for l in L:print([round(float(x),3) for x in l])
P=[rings(L,72)]
for s,sg in(('l',1),('r',-1)):
    a,b,c=H['upperarm_'+s],H['lowerarm_'+s],H['hand_'+s];d=(c-b)/np.linalg.norm(c-b);p0=a+(a-b)*.10;P.append(tube([p0,a,a+(b-a)*.35,a+(b-a)*.7,b,b+(c-b)*.5,c,c+d*.055],[(.070,.080),(.086,.098),(.083,.094),(.078,.086),(.074,.080),(.067,.072),(.062,.066),(.061,.064)]))
v,f=union(P,.0088);print('заготовка',len(v),round(time.time()-t0,1))
# вырезы: подол, рукава, ворот, разрез спереди ниже пояса
ha={s:(H['hand_'+s],(H['hand_'+s]-H['lowerarm_'+s])/np.linalg.norm(H['hand_'+s]-H['lowerarm_'+s])) for s in'lr'}
def keep(p):
    if p[1]<hem+.012:return False
    for s,sg in(('l',1),('r',-1)):
        if p[0]*sg>.25 and (p-ha[s][0])@ha[s][1]>.045:return False
    if p[1]>H['neck_01'][1]+.002 and abs(p[0])<.09:return False
    if p[1]<wy-.03 and p[2]>.03 and abs(p[0]-.012)<.0046:return False
    return True
v,f=cut(v,f,keep);print('скроено',len(v),len(f))
# пояс стягивает: кольцо на талии идёт к обхвату тела
c,A_,R=section(trunk,wy);a=np.arctan2(v[:,0]-c[0],v[:,2]-c[1]);tgt=np.interp(a,A_,R,period=2*np.pi)+.016;g=v.copy();on=(abs(v[:,1]-wy)<.021)&(abs(v[:,0])<.25);g[on,0]=c[0]+np.sin(a[on])*tgt[on];g[on,2]=c[1]+np.cos(a[on])*tgt[on];pin=on.astype(float)
neck=(v[:,1]>H['neck_01'][1]-.012)&(abs(v[:,0])<.10);pin[neck]=1.
bi,bf=bodymesh(V);St=[lbs(V,place(V,stance(V,t=t))[0])[bi] for t in(.34,.67,1.)]
w=simulate(v,f,[(0,V[bi],bf),(.33,St[0],bf),(.67,St[1],bf),(1,St[2],bf)],pin=pin,goal=g,frames=80)
pickle.dump(dict(V0=v,V=w,F=f,body=St[2],bf=bf,wy=wy),open('shapan1.pkl','wb'));print('готово',round(time.time()-t0,1))
