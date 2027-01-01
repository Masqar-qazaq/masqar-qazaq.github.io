# одёжка малыша: рубашка и штаны падают на тело в Blender вдвое крупнее (так ткань ложится ровнее), потом уменьшаем. python3 tik_n.py jeide shalbar
from tigu import *;import pickle,sys
from tik import tall
from sabi_t import tel
SC=2.
def TEL():return tall(shape(tel(.60)),.78)
def save(n,**k):pickle.dump(k,open(f'/home/claude/adam/tk_{n}.pkl','wb'));print('=== сшито',n,flush=True)
def small(w,m):
    at=m.get('at');q=dict(m)
    for k in('wy','hem','over','slit','neck'):
        if isinstance(q.get(k),(int,float)):q[k]=q[k]/SC
    if q.get('ny') is not None:q['ny']=np.asarray(q['ny'],float)/SC
    return w/SC,q
def jeide():
    V=TEL()*SC;v,f,pin,g,m=robe(V,hem=.47,ease=(.036,.042,.046),flare=(.045,.055),sleeve=(.084,.078,.060),over=.0,vneck=None,slit=None,waistless=True,vox=.0094,shoulder=.040,neck=.004);V0=v.copy();B_=steps(V);w=simulate(v,f,B_,pin=pin,goal=g,frames=64,bend=9.,mass=.34,tens=24.);w_,q=small(w,m);save('jeide_n',V=w_,F=f,m=q,V0=V0/SC)
def leg_r(V,a,b,n=72):
    """радиусы ноги: самая далёкая точка от оси на семи высотах"""
    bi=ids('body');s=np.sign(a[0]);P=V[bi];P=P[P[:,0]*s>0];d=(b-a)/np.linalg.norm(b-a);L=np.linalg.norm(b-a);t=(P-a)@d/L;r=np.linalg.norm((P-a)-np.outer((P-a)@d,d),axis=1);o=[]
    for q in(.15,.4,.65,.95):k=np.abs(t-q)<.07;o.append(np.percentile(r[k&(r<.22)],92))
    return o
def shalbar():
    V=TEL()*SC;H,_=heads(V);hy=H['thigh_l'][1];wy=H['spine_01'][1]+.02;A=np.linspace(-np.pi,np.pi,72,endpoint=False);L=[];e0=.030
    for y,e in((hy-.05,e0),(hy-.01,e0),(hy+.04,e0),(wy,e0*.8),(wy+.03,e0*.6)):c,_,R=hull(V,y);L.append((y,c,R+e))
    P=[shell(L)]
    for s in'lr':
        a,b,c=H['thigh_'+s],H['calf_'+s],H['foot_'+s];r=leg_r(V,a,b);q=leg_r(V,b,c);print(s,np.round(r,3),np.round(q,3));d=(c-b)/np.linalg.norm(c-b);e=.030
        P.append(tube([a+(a-b)*.05,a+(b-a)*.18,a+(b-a)*.45,a+(b-a)*.75,b,b+(c-b)*.35,b+(c-b)*.7,c+d*.0],[max(r[0],.10),r[0]+e,r[1]+e,r[2]+e,max(r[3],q[0])+e,q[1]+e,q[1]+e*.95,q[3]+e*.75]))
    v,f=union(P,.0094);zc={s:(H['calf_'+s],H['foot_'+s]) for s in'lr'}
    def keep(p):
        if p[1]>wy:return False
        for s,(b,c) in zc.items():
            d=(c-b)/np.linalg.norm(c-b)
            if (p-c)@d>-.028 and p[0]*c[0]>0:return False
        return True
    v,f=cut(v,f,keep);v=hem_(v,f);pin=np.zeros(len(v));g=v.copy();c,A_,R=hull(V,wy);on=v[:,1]>wy-.020;a=np.arctan2(v[:,0]-c[0],v[:,2]-c[1]);t=np.interp(a,A_,R,period=2*np.pi)+.012;g[on,0]=c[0]+np.sin(a[on])*t[on];g[on,2]=c[1]+np.cos(a[on])*t[on];pin[on]=1.
    V0=v.copy();B_=steps(V);w=simulate(v,f,B_,pin=pin,goal=g,frames=64,bend=10.,mass=.40,tens=26.,shrink=-.05);save('shalbar_n',V=w/SC,F=f,m=dict(wy=wy/SC,hem=H['foot_l'][1]/SC,at=dict(arm=np.zeros(len(v)))),V0=V0/SC)
if __name__=='__main__':
    if len(sys.argv)<2 or sys.argv[1]=='t':
        V=TEL();H,_=heads(V);print({k:H[k].round(3).tolist() for k in('pelvis','spine_01','spine_03','neck_01','head','upperarm_l','lowerarm_l','hand_l','thigh_l','calf_l','foot_l','ball_l')});Q=lbs(V,place(V,stance(V))[0]);b=ids('body');print('низ',Q[b][:,1].min(),'верх',Q[b][:,1].max())
    else:
        for n in sys.argv[1:]:globals()[n]()
