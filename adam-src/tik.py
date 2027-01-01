# шьём всё по очереди: python3 tik.py er qart … -> tk_<имя>.pkl (ткань после падения, тело в той же позе, разметка)
from tigu import *;import pickle,os
CUT=[];_robe=robe
def robe(*a,**k):r=_robe(*a,**k);CUT.append(r[0].copy());return r
MALE={'asian-male-young':.72,'asian-male-old':.28,'universal-male-young-averagemuscle-averageweight':.72,'universal-male-old-averagemuscle-averageweight':.28}
FEM={'asian-female-young':.75,'asian-female-old':.25,'universal-female-young-averagemuscle-averageweight':.75,'universal-female-old-averagemuscle-averageweight':.25}
def kid(g,k=.66):return {f'asian-{g}-child':k,f'universal-{g}-child-averagemuscle-averageweight':k,f'asian-{g}-baby':1-k,f'universal-{g}-baby-averagemuscle-averageweight':1-k}
KID=[(a,b*.5) for g in('male','female') for a,b in kid(g).items()]
def tall(V,h):return V*(h/V[ids('body')][:,1].max())
BODY=dict(m=lambda:tall(shape(MALE),1.72),f=lambda:tall(shape(FEM),1.61),k=lambda:tall(shape(KID),1.20))
def save(n,**k):k.setdefault('V0',CUT[-1]);pickle.dump(k,open(f'/home/claude/adam/tk_{n}.pkl','wb'));print('=== сшито',n,flush=True)
def er():
    V=BODY['m']();v,f,pin,g,m=robe(V,hem=.27);B_=steps(V);w=simulate(v,f,B_,pin=pin,goal=g,frames=72,bend=14.,mass=.45,tens=30.);save('er',V=w,F=f,m=m)
def qart():
    V=BODY['m']();v,f,pin,g,m=robe(V,hem=.15,ease=(.060,.065,.07),flare=(.10,.12),sleeve=(.096,.088,.078),over=.05,vneck=(.056,.24,.014),cinch=.022,slit=.014);B_=steps(V);w=simulate(v,f,B_,pin=pin,goal=g,frames=76,bend=22.,mass=.55,tens=35.);save('qart',V=w,F=f,m=m)
def bala():
    V=BODY['k']();v,f,pin,g,m=robe(V,hem=.40,ease=(.034,.036,.040),flare=(.055,.07),sleeve=(.066,.058,.050),over=.03,vneck=(.040,.11,.008),slit=.008,cinch=.012,vox=.0068,shoulder=.036);B_=steps(V);w=simulate(v,f,B_,pin=pin,goal=g,frames=70,bend=8.,mass=.40,tens=28.);save('bala',V=w,F=f,m=m)
def kopa():  # халат батыра под кольчугой, короче
    V=BODY['m']();v,f,pin,g,m=robe(V,hem=.40,flare=(.07,.10),over=.03);B_=steps(V);w=simulate(v,f,B_,pin=pin,goal=g,frames=70,bend=12.,mass=.45,tens=30.);save('kopa',V=w,F=f,m=m)
def koilek(): # платье женщины: длинное, в сборку от талии
    V=BODY['f']();v,f,pin,g,m=robe(V,hem=.045,ease=(.026,.040,.070),flare=(.17,.20),sleeve=(.066,.064,.060),over=.035,vneck=None,slit=None,cinch=.006,belt=.045,nfold=17,fold=.075,shoulder=.040);B_=steps(V);w=simulate(v,f,B_,pin=pin,goal=g,frames=80,bend=3.,mass=.28,tens=22.);save('koilek',V=w,F=f,m=m)
def koilek_k(): # платье девочки
    V=BODY['k']();v,f,pin,g,m=robe(V,hem=.17,ease=(.022,.030,.055),flare=(.13,.15),sleeve=(.052,.050,.046),over=.02,vneck=None,slit=None,cinch=.006,belt=.03,vox=.0068,nfold=15,fold=.075,shoulder=.032);B_=steps(V);w=simulate(v,f,B_,pin=pin,goal=g,frames=76,bend=2.5,mass=.26,tens=20.);save('koilek_k',V=w,F=f,m=m)
def kimeshek(): # белый убор замужней женщины: закрывает голову, шею, плечи и грудь, лицо открыто, сзади спускается углом
    from kozgal import ID
    piv=pickle.load(open('/home/claude/adam/suyek.pkl','rb'))['B']['f']['piv'];k=piv[ID['calf_l']][1]/.49;d=pickle.load(open('/home/claude/adam/tk_koilek.pkl','rb'));r=pickle.load(open('/home/claude/adam/kz_koilek.pkl','rb'));T=[tuple(int(i) for i in f) for f in d['F']]
    HA=pickle.load(open('/home/claude/adam/bas_a.pkl','rb'));Q=[tuple(q) for q in HA['F']];hs=[HA['H'][n]['V'] for n in('ana','aje','kelin')];e=HA['H']['ana']['eye']['l']['c'];top=max(h[:,1].max() for h in hs);hv=np.vstack(hs);ny=piv[ID['neck']]
    # опора для ткани — гладкое тело с запасом на платье и камзол, без щелей, где полотно может застрять
    SB=pickle.load(open('/home/claude/adam/suyek.pkl','rb'));bu=SB['body'];rb={int(i):j for j,i in enumerate(bu)};BF=[tuple(rb[int(i)] for i in f) for f in SB['F']];BV=SB['B']['f']['V'][bu];hw=SB['B']['f']['W'][bu][:,ID['head']];me=obj_('t',BV,BF);nn=np.zeros(len(BV)*3);me.data.vertices.foreach_get('normal',nn);nn=I(nn.reshape(-1,3));drop(me);BV=BV+nn*(.024*k*(1-hw)+.0035*k*hw)[:,None];CV,CF=union([(BV,BF)],.0085,smooth=8)
    A=np.linspace(-np.pi,np.pi,72,endpoint=False);ell=lambda rx,rz:1/np.sqrt((np.sin(A)/rx)**2+(np.cos(A)/rz)**2);L=[]
    def ring(y,ease):
        p=hv[abs(hv[:,1]-y)<.010][:,[0,2]];c=np.array([0,(p[:,1].max()+p[:,1].min())/2]);h=p[ConvexHull(p).vertices]-c;a=np.arctan2(h[:,0],h[:,1]);q=np.argsort(a);return c,np.interp(A,a[q],np.hypot(h[q,0],h[q,1]),period=2*np.pi)+ease
    ch=e[1]-.112*k # подбородок
    for y,rx,rz,cz in((ny[1]-.42*k,.292,.180,-.01),(ny[1]-.30*k,.286,.178,-.005),(ny[1]-.17*k,.272,.170,.0),(ny[1]-.10*k,.245,.152,.0),(ny[1]-.05*k,.198,.132,.0),(ny[1]-.012*k,.140,.122,.010)):L.append((y,(0,cz),ell(rx*k,rz*k)))
    for y in np.linspace(ch+.012*k,top-.030*k,7):L.append((y,)+ring(y,.010*k))
    c,R=ring(top-.012*k,.006*k);L.append((top-.006*k,c,R*.92));L.append((top+.008*k,c,R*.55));L.append((top+.012*k,c,R*.10));v,f=shell(L)
    v,f=union([(v,f)],.0082);cy=e[1]-.028*k;rx,ry=.066*k,.092*k
    def keep(p):
        b=.5-.5*np.cos(np.arctan2(p[0],p[2]-.0));yb=ny[1]-(.215+.02*(1-b)-.035*np.sin(np.pi*b))*k-(.20*k*max(0,b-.70)/.30 if b>.70 else 0)
        if p[1]<yb:return False
        if p[2]>e[2]-.062*k and (p[0]/rx)**2+((p[1]-cy)/ry)**2<1:return False
        return True
    v,f=cut(v,f,keep);v=hem_(v,f);t=np.sqrt((v[:,0]/rx)**2+((v[:,1]-cy)/ry)**2);fr=(v[:,2]>e[2]-.075*k)&(t<1.16);t2=BVHTree.FromPolygons([Vector(p) for p in HA['H']['ana']['V']],[tuple(int(i) for i in q) for q in HA['F']]);pin=np.zeros(len(v));g=v.copy()
    for i in np.nonzero(fr)[0]:q,n,_,_=t2.find_nearest(Vector(v[i]));q=np.array(q);n=np.array(n);n=n if (v[i]-q)@n>0 else -n;g[i]=q+n*.0050*k;pin[i]=1. if t[i]<1.07 else .6
    bf=[(0.,CV,CF),(1.,CV,CF)];w=simulate(v,f,bf[:1],pin=pin,goal=g,frames=58,bend=2.2,mass=.22,tens=18.,dist=.0045,settle=None);E_=edges_(f);pickle.dump(dict(V=w,F=f,V0=v,e=e,top=top,cy=cy,rx=rx,ry=ry),open('/home/claude/adam/tk_kimeshek.pkl','wb'));print('=== сшито kimeshek',len(w),flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        try:globals()[n]()
        except Exception as e:
            import traceback;traceback.print_exc()
