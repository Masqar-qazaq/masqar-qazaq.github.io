# төбет и тазы: форма по костям волкодава 0 A.D., но доли тела свои у каждой породы
from dene import *
from it import dog,D as DOGN
import numpy as np
ID={n:i for i,n in enumerate(DOGN)}
def frame(breed):
    """точки вращения костей для породы: длины ног, шеи и туловища"""
    r=dog();p0=r.pivot;n=len(DOGN);S=np.ones((n,3));q=np.zeros((n,3));f=lambda l,x,y,z:[S.__setitem__(ID[a],(x,y,z)) for a in l]
    if breed=='tobet':
        g=1.045;f(['spine1','spine2'],1,1,.98);f(['Neck1','Neck2','Neck3'],1,.72,1.0);f([a+s for s in('_L','_R') for a in('FrontShoulder','FrontLeg1','FrontLeg2','FrontLeg3','BackLeg1','BackLeg2','BackLeg3')],1.32,.985,1)
    elif breed=='mysyq':g=.352;f(['spine1','spine2'],1,1,1.17);f(['Neck1','Neck2','Neck3'],1,.50,.66);f(['Tail1','Tail2','Tail3','Tail4','Tail5'],1,2.15,1);f([a+s for s in('_L','_R') for a in('FrontShoulder','FrontLeg1','FrontLeg2','BackLeg1','BackLeg2')],1,.98,1)
    else:g=.935;f(['Neck1','Neck2','Neck3'],1,.97,.99);f([a+s for s in('_L','_R') for a in('FrontLeg1','FrontLeg2','BackLeg1','BackLeg2')],.96,1.035,1);f([a+s for s in('_L','_R') for a in('FrontLeg3','BackLeg3')],.96,1.06,1)
    wide={'tobet':1.30,'tazy':.92,'mysyq':1.02}[breed]
    for i,a in enumerate(DOGN):
        p=r.parent[i]
        if p<0:q[i]=p0[i];continue
        d=(p0[i]-p0[p])*S[p]
        if a.startswith(('FrontShoulder','BackLeg1')):d=(p0[i]-p0[p])*np.array([wide,1,1])
        q[i]=q[p]+d
    q*=g;low=min(q[ID[a]][1]-p0[ID[a]][1]*{'tobet':1.35,'tazy':1.,'mysyq':.34}[breed] for a in('FrontToe_L','BackToe_L'));q[:,1]-=low;r.pivot=q;return r
def tazy(r):
    p=lambda n:r.pivot[ID[n]].copy();b=Dene(r.pivot,k=.030,h=.030);H=p('Head');wy=p('spine2')[1];U=lambda x,y,z:H+V(x,y,z)
    b.ball((0,wy-.112,.082),(.070,.158,.165),'spine2',k=.05,h=.06).ball((0,wy-.082,-.050),(.064,.116,.170),'spine1',k=.06,h=.06).tube([(0,wy-.028,.02),(0,wy-.020,-.12),(0,wy-.022,-.27)],[.056,.054,.054],['spine2','spine1','wolfhound'],k=.05,h=.06,sx=.95).tube([(0,wy-.10,-.08),(0,wy-.050,-.25)],[.048,.044],['spine1','wolfhound'],k=.06,h=.06)
    b.ball((0,wy-.050,-.315),(.060,.068,.100),'wolfhound',rot=rotx(-.34),k=.05,h=.05).ball((0,wy+.016,.085),(.026,.040,.11),'spine2',k=.05,h=.05).ball((0,wy-.110,.200),(.038,.072,.042),'spine2',k=.05,h=.05)
    n1,n2,n3=p('Neck1'),p('Neck2'),p('Neck3');b.tube([n1+V(0,-.034,-.03),n1+V(0,-.014,.022),n2+V(0,-.002,0),n3+V(0,.004,-.004),H+V(0,.008,.004)],[.078,.064,.050,.041,.037],['spine2','Neck1','Neck2','Neck3','Head'],k=.045,h=.05,sx=.82)
    # голова: узкая, длинная, лоб почти без перехода
    b.ball(U(0,.018,.040),(.0375,.036,.060),'Head',rot=rotx(.10),k=.025,h=.02).tube([U(0,.010,.070),U(0,-.004,.125),U(0,-.0135,.200)],[.0310,.0215,.0138],['Head','Head','Head'],k=.022,h=.02,sx=.82).ball(U(0,-.0065,.2095),(.0100,.0088,.0085),'Head',k=.007,h=.02)
    def head(s,n):
        b.ball(U(s*.021,-.002,.060),(.016,.023,.034),'Head',k=.02,h=.02).ball(U(s*.0185,.0285,.074),(.010,.008,.019),'Head',k=.014,h=.02)
        b.cone(U(s*.033,.038,.026),U(s*.042,.018,.026),.0120,.015,'ear1_'+n,k=.010,h=.010,sx=.55).ball(U(s*.0480,-.030,.030),(.0062,.062,.0265),'ear1_'+n,rot=rotz(s*.10)@rotx(.05),k=.012,h=.010)
    b.two(head);b.jaw=[len(b.L)];b.tube([U(0,-.018,.050),U(0,-.0235,.115),U(0,-.0275,.186)],[.0170,.0125,.0088],['Jaw2','Jaw2','Jaw2'],k=.003,h=.012,sx=.95)
    def legs(s,n):
        sh,l1,l2,l3,to=[p(a+'_'+n) for a in('FrontShoulder','FrontLeg1','FrontLeg2','FrontLeg3','FrontToe')]
        b.tube([V(s*.036,wy+.004,.080),l1+V(-s*.010,.004,-.018)],[.030,.036],['FrontShoulder_'+n]*2,k=.05,h=.035,sx=.78).tube([l1+V(-s*.010,0,-.018),l2+V(0,.006,-.010)],[.034,.0235],['FrontLeg1_'+n]*2,k=.04,h=.026,sx=.85).ball(l2+V(0,.012,-.024),(.012,.018,.014),'FrontLeg2_'+n,k=.02,h=.02)
        b.tube([l2,l2+V(0,-.060,.003),l3],[.0230,.0195,.0142],['FrontLeg2_'+n]*3,k=.016,h=.018,sx=.86).ball(l3+V(0,.004,.001),(.0158,.022,.0172),'FrontLeg3_'+n,k=.012,h=.014).tube([l3,to+V(0,.006,-.002)],[.0136,.0134],['FrontLeg3_'+n]*2,k=.012,h=.014)
        paw(b,to,s,'FrontToe_'+n,.98)
        h1,h2,h3,ht=[p(a+'_'+n) for a in('BackLeg1','BackLeg2','BackLeg3','BackToe')]
        b.ball((h1+h2)/2+V(-s*.006,.050,-.026),(.036,.142,.084),'BackLeg1_'+n,rot=rotx(-.10),k=.05,h=.035).tube([h1+V(-s*.008,-.02,.012),h2+V(0,.010,.010)],[.052,.029],['BackLeg1_'+n]*2,k=.04,h=.03,sx=.72).ball(h2+V(0,.004,.014),(.019,.025,.019),'BackLeg2_'+n,k=.02,h=.02)
        b.tube([h2+V(0,0,-.002),h2+(h3-h2)*.55+V(0,.004,.002),h3+V(0,.010,.004)],[.0290,.0195,.0138],['BackLeg2_'+n]*3,k=.02,h=.022,sx=.82).ball(h2+(h3-h2)*.28+V(0,-.002,-.018),(.017,.062,.024),'BackLeg2_'+n,rot=rotx(.55),k=.025,h=.022).tube([h3+V(0,.048,-.013),h3+V(0,.012,-.010)],[.0060,.0100],['BackLeg2_'+n]*2,k=.018,h=.016)
        b.ball(h3+V(0,.006,-.006),(.0134,.0195,.0165),'BackLeg3_'+n,k=.012,h=.014).tube([h3,ht+V(0,.006,-.004)],[.0130,.0130],['BackLeg3_'+n]*2,k=.012,h=.014);paw(b,ht,s,'BackToe_'+n,.92)
    b.two(legs);t=[p('Tail%d'%i) for i in(1,2,3,4,5)];e=t[4]+(t[4]-t[3])*1.05;b.tip=e
    b.tube([t[0]+V(0,.036,.050)]+t+[e],[.024,.0165,.0120,.0098,.0082,.0068,.0045],['wolfhound','Tail1','Tail2','Tail3','Tail4','Tail5','Tail5'],k=.030,h=.016)
    return b
def paw(b,to,s,bone,g):
    y=.0165*g;b.ball((to[0],y+.003,to[2]+.004*g),(.0185*g,.0170*g,.0270*g),bone,k=.010,h=.012)
    for i,(x,z) in enumerate(((-.0125,.022),(-.0045,.030),(.0045,.030),(.0125,.022))):b.ball((to[0]+x*g,.0115*g,to[2]+z*g),(.0072*g,.0112*g,.0135*g),bone,k=.0045,h=.012)
def tobet(r):
    p=lambda n:r.pivot[ID[n]].copy();b=Dene(r.pivot,k=.045,h=.045);H=p('Head');wy=p('spine2')[1];U=lambda x,y,z:H+V(x,y,z)
    b.ball((0,wy-.128,.070),(.138,.218,.225),'spine2',k=.07,h=.08).ball((0,wy-.112,-.085),(.130,.188,.210),'spine1',k=.07,h=.08).tube([(0,wy-.045,.02),(0,wy-.036,-.14),(0,wy-.045,-.28)],[.110,.110,.104],['spine2','spine1','wolfhound'],k=.07,h=.08,sx=1.04)
    b.ball((0,wy-.088,-.335),(.112,.118,.125),'wolfhound',rot=rotx(-.25),k=.07,h=.07).ball((0,wy+.012,.100),(.060,.070,.14),'spine2',k=.07,h=.07).ball((0,wy-.130,.235),(.092,.120,.078),'spine2',k=.07,h=.07)
    n1,n2,n3=p('Neck1'),p('Neck2'),p('Neck3');b.tube([n1+V(0,-.050,-.03),n1+V(0,-.030,.02),n2+V(0,-.006,0),n3,H+V(0,.004,.004)],[.142,.134,.122,.106,.090],['spine2','Neck1','Neck2','Neck3','Head'],k=.07,h=.07,sx=.90)
    # голова: широкий череп, скулы, короткая тупая морда
    b.ball(U(0,.026,.046),(.0800,.0660,.0880),'Head',k=.04,h=.03).tube([U(0,.004,.095),U(0,-.018,.186)],[.0530,.0405],['Head','Head'],k=.030,h=.03,sx=1.02).ball(U(0,.002,.2145),(.0190,.0150,.0140),'Head',k=.012,h=.03).ball(U(0,.060,.030),(.040,.026,.055),'Head',k=.04,h=.03)
    def head(s,n):
        b.ball(U(s*.050,-.006,.056),(.034,.046,.055),'Head',k=.035,h=.03).ball(U(s*.030,.052,.108),(.020,.013,.022),'Head',k=.020,h=.03).ball(U(s*.024,-.040,.156),(.019,.025,.048),'Head',k=.018,h=.03)
        b.ball(U(s*.069,.072,.026),(.0110,.0230,.0200),'ear1_'+n,rot=rotz(-s*.50)@rotx(.2),k=.014,h=.014)
    b.two(head);b.jaw=[len(b.L)];b.tube([U(0,-.044,.048),U(0,-.0525,.105),U(0,-.0540,.166)],[.0430,.0370,.0290],['Jaw2','Jaw2','Jaw2'],k=.004,h=.02,sx=1.02)
    def legs(s,n):
        sh,l1,l2,l3,to=[p(a+'_'+n) for a in('FrontShoulder','FrontLeg1','FrontLeg2','FrontLeg3','FrontToe')]
        b.tube([V(s*.072,wy-.005,.085),l1+V(-s*.010,.004,-.012)],[.058,.064],['FrontShoulder_'+n]*2,k=.08,h=.05,sx=.85).tube([l1+V(-s*.010,0,-.012),l2+V(0,.006,-.012)],[.060,.046],['FrontLeg1_'+n]*2,k=.05,h=.04,sx=.90).ball(l2+V(0,.012,-.034),(.024,.030,.024),'FrontLeg2_'+n,k=.03,h=.03)
        b.tube([l2,l2+V(0,-.070,.002),l3],[.0450,.0400,.0320],['FrontLeg2_'+n]*3,k=.025,h=.028,sx=.94).ball(l3+V(0,.004,.001),(.0325,.036,.0340),'FrontLeg3_'+n,k=.02,h=.022).tube([l3,to+V(0,.008,-.004)],[.0300,.0300],['FrontLeg3_'+n]*2,k=.02,h=.022)
        paw(b,to,s,'FrontToe_'+n,1.80)
        h1,h2,h3,ht=[p(a+'_'+n) for a in('BackLeg1','BackLeg2','BackLeg3','BackToe')]
        b.ball((h1+h2)/2+V(-s*.006,.050,-.030),(.062,.168,.122),'BackLeg1_'+n,rot=rotx(-.10),k=.07,h=.05).tube([h1+V(-s*.010,-.02,.012),h2+V(0,.010,.008)],[.082,.054],['BackLeg1_'+n]*2,k=.05,h=.045,sx=.80).ball(h2+V(0,.0,.014),(.037,.042,.034),'BackLeg2_'+n,k=.03,h=.03)
        b.tube([h2+V(0,0,-.002),h2+(h3-h2)*.55+V(0,.004,.002),h3+V(0,.010,.004)],[.0530,.0400,.0300],['BackLeg2_'+n]*3,k=.03,h=.034,sx=.88).ball(h2+(h3-h2)*.30+V(0,-.002,-.024),(.034,.074,.040),'BackLeg2_'+n,rot=rotx(.55),k=.035,h=.034)
        b.ball(h3+V(0,.006,-.008),(.0290,.0340,.0320),'BackLeg3_'+n,k=.02,h=.022).tube([h3,ht+V(0,.010,-.006)],[.0280,.0280],['BackLeg3_'+n]*2,k=.02,h=.022);paw(b,ht,s,'BackToe_'+n,1.68)
    b.two(legs);t=[p('Tail%d'%i) for i in(1,2,3,4,5)];e=t[4]+(t[4]-t[3])*.75;b.tip=e
    b.tube([t[0]+V(0,.045,.060)]+t+[e],[.045,.036,.040,.043,.041,.032,.012],['wolfhound','Tail1','Tail2','Tail3','Tail4','Tail5','Tail5'],k=.045,h=.03)
    return b
def mysyq(r):
    p=lambda n:r.pivot[ID[n]].copy();b=Dene(r.pivot,k=.014,h=.014);H=p('Head');wy=p('spine2')[1];U=lambda x,y,z:H+V(x,y,z)
    b.ball((0,wy-.030,.034),(.0400,.0520,.0700),'spine2',k=.03,h=.03).ball((0,wy-.030,-.030),(.0425,.0500,.0720),'spine1',k=.03,h=.03).tube([(0,wy-.016,.015),(0,wy-.016,-.055),(0,wy-.018,-.115)],[.0350,.0370,.0370],['spine2','spine1','wolfhound'],k=.02,h=.03)
    b.ball((0,wy-.024,-.132),(.0370,.0420,.0440),'wolfhound',rot=rotx(-.25),k=.025,h=.025).ball((0,wy-.030,.084),(.0290,.0400,.0270),'spine2',k=.02,h=.02)
    n1,n2,n3=p('Neck1'),p('Neck2'),p('Neck3');b.tube([n1+V(0,-.016,-.006),n2+V(0,-.004,-.002),n3+V(0,.001,-.001),H+V(0,.004,.002)],[.0400,.0345,.0310,.0290],['spine2','Neck2','Neck3','Head'],k=.022,h=.022,sx=.92)
    # голова круглая, морда короткая, скулы широкие
    b.ball(U(0,.0110,.0200),(.0345,.0300,.0350),'Head',k=.014,h=.012).ball(U(0,-.0070,.0470),(.0165,.0120,.0160),'Head',k=.013,h=.012).ball(U(0,.0070,.0440),(.0130,.0120,.0150),'Head',k=.014,h=.012).ball(U(0,.0000,.0632),(.0042,.0033,.0034),'Head',k=.004,h=.012)
    def head(s,n):
        b.ball(U(s*.0200,-.0050,.0270),(.0165,.0165,.0190),'Head',k=.012,h=.012).ball(U(s*.0072,-.0085,.0545),(.0088,.0074,.0088),'Head',k=.006,h=.012).ball(U(s*.0170,.0080,.0425),(.0098,.0090,.0092),'Head',k=.004,h=.012)
        b.leaf(U(s*.0205,.0290,.0165),U(s*.0285,.0610,.0110),.0158,.0030,'ear1_'+n,face=s*.45,k=.006,h=.006,cup=.0060)
    b.two(head);b.jaw=[len(b.L)];b.tube([U(0,-.0160,.0240),U(0,-.0178,.0500)],[.0110,.0074],['Jaw2','Jaw2'],k=.0015,h=.008)
    def legs(s,n):
        sh,l1,l2,l3,to=[p(a+'_'+n) for a in('FrontShoulder','FrontLeg1','FrontLeg2','FrontLeg3','FrontToe')]
        b.tube([V(s*.0190,wy+.002,.034),l1+V(-s*.003,.002,-.004)],[.0170,.0190],['FrontShoulder_'+n]*2,k=.024,h=.016,sx=.8).tube([l1+V(-s*.003,0,-.004),l2+V(0,.003,-.004)],[.0180,.0145],['FrontLeg1_'+n]*2,k=.018,h=.013,sx=.9)
        b.tube([l2,l2+V(0,-.024,.001),l3],[.0140,.0122,.0098],['FrontLeg2_'+n]*3,k=.008,h=.010).ball(l3+V(0,.001,0),(.0098,.0110,.0104),'FrontLeg3_'+n,k=.006,h=.008).tube([l3,to+V(0,.002,-.002)],[.0092,.0098],['FrontLeg3_'+n]*2,k=.006,h=.008);paw(b,to,s,'FrontToe_'+n,.62)
        h1,h2,h3,ht=[p(a+'_'+n) for a in('BackLeg1','BackLeg2','BackLeg3','BackToe')]
        b.ball((h1+h2)/2+V(0,.014,-.008),(.0205,.0520,.0390),'BackLeg1_'+n,rot=rotx(-.10),k=.022,h=.018).tube([h1+V(0,-.006,.004),h2+V(0,.003,.004)],[.0280,.0180],['BackLeg1_'+n]*2,k=.018,h=.015,sx=.85)
        b.tube([h2+V(0,0,-.001),h2+(h3-h2)*.55+V(0,.001,.001),h3+V(0,.004,.002)],[.0180,.0135,.0098],['BackLeg2_'+n]*3,k=.012,h=.011,sx=.9).ball(h3+V(0,.002,-.002),(.0095,.0120,.0110),'BackLeg3_'+n,k=.006,h=.008).tube([h3,ht+V(0,.003,-.002)],[.0090,.0092],['BackLeg3_'+n]*2,k=.006,h=.008);paw(b,ht,s,'BackToe_'+n,.58)
    b.two(legs);t=[p('Tail%d'%i) for i in(1,2,3,4,5)];e=t[4]+(t[4]-t[3])*.8;b.tip=e
    b.tube([t[0]+V(0,.012,.016)]+t+[e],[.0125,.0108,.0100,.0095,.0090,.0083,.0050],['wolfhound','Tail1','Tail2','Tail3','Tail4','Tail5','Tail5'],k=.012,h=.012)
    return b
if __name__=='__main__':
    from vid import view;import time
    L=[];Lh=[]
    for n,f in(('tobet',tobet),('tazy',tazy)):
        t=time.time();r=frame(n);b=f(r);P,T=b.skin(.005 if n=='tobet' else .004);H=r.pivot[ID['Head']];k=lambda X:np.clip(1.25-np.linalg.norm((X-H-V(0,0,.09))/V(1,1,1.2),axis=1)/.16,0,1);P2,T2=simple(P,T,1700,k);print(n,'треугольников',len(T),'→',len(T2),'точек',len(P2),'рост',P2.min(0).round(3),P2.max(0).round(3),'холка',round(float(P[np.abs(P[:,2]-.09)<.02][:,1].max()),3),round(time.time()-t,1),'с');m=dict(P=P2,T=T2);L.append((n,m));Lh.append((n,m,H))
    view(L,'/home/claude/mal/pre/ittor.jpg');
    from PIL import Image
    S=[]
    for n,m,H in Lh:f=f'/home/claude/mal/pre/ittor_{n}.jpg';view([(n,m)],f,eyes=((.95,H[1]+.06,H[2]+.10),(.58,H[1]+.12,H[2]+.72),(0,H[1]+.03,H[2]+1.05),(-.45,H[1]+.36,H[2]-.5)),at=(0,H[1]-.01,H[2]+.07),lens=88);S.append(Image.open(f))
    A=Image.open('/home/claude/mal/pre/ittor.jpg');W=Image.new('RGB',(2080,A.size[1]+860));W.paste(A,(0,0));[W.paste(x,(0,A.size[1]+430*i)) for i,x in enumerate(S)];W.save('/home/claude/mal/pre/ittor.jpg',quality=88);print(W.size)
