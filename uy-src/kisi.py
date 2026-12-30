# люди внутри юрты: те же тела MakeHuman (CC0), сидят по-казахски — малдас, на коленях; подробнее, чем люди в ауле
# запуск: python3 kisi.py [кого...]  → kisi/<имя>.pkl и снимки pre/<имя>_*.png
import sys;sys.path.insert(0,'/home/claude/folk')
from who import *
import pickle,os
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from mathutils import noise
os.makedirs('/home/claude/uy/kisi',exist_ok=True)
def unit(v):v=np.array(v,float);return v/np.linalg.norm(v)
def pose(A,L):
    # A: рука -> (направление плеча, предплечья); L: нога -> (бедро, голень, стопа)
    def f(V):
        q=joints(V);R={}
        for k,(u,w) in A.items():
            Ru=between(q['el_'+k]-q['sh_'+k],unit(u));Rf=between(Ru@(q['ha_'+k]-q['el_'+k]),unit(w));R['uarm_'+k]=(Ru,q['sh_'+k],None);R['larm_'+k]=(Ru.T@Rf@Ru,q['el_'+k],'uarm_'+k)
        for k,(u,w,t) in L.items():
            Ru=between(q['knee_'+k]-q['hip_'+k],unit(u));Rf=between(Ru@(q['ankle_'+k]-q['knee_'+k]),unit(w));G=Rf@Ru;Rz=between(G@np.array([0,-.25,1.]),unit(t))
            R['thigh_'+k]=(Ru,q['hip_'+k],None);R['calf_'+k]=(Ru.T@Rf@Ru,q['knee_'+k],'thigh_'+k);R['foot_'+k]=(G.T@Rz@G,q['ankle_'+k],'calf_'+k)
        return lbs(V,q,R)
    return f
REST={'l':((.30,-.88,.36),(-.34,-.34,.88)),'r':((-.30,-.88,.36),(.34,-.34,.88))}
MALDAS={'l':((.72,-.05,.69),(-.90,-.14,.36),(-.86,-.10,.50)),'r':((-.72,-.05,.69),(.90,-.12,.16),(.90,-.10,.42))} # ноги накрест
TIZE={'l':((.30,-.02,.95),(.02,-.16,-1.),(0,-.2,-1.)),'r':((-.30,-.02,.95),(-.02,-.16,-1.),(0,-.2,-1.))} # на коленях, сидя на пятках
class Sit(Man):
    def __init__(s,parts,height,legs=MALDAS,arms=REST,sink=.0,girth=1.0):
        Man.__init__(s,parts,height,arms=lambda V:V);V0=s.V;s.low=None
        if girth!=1:V0=V0.copy();V0[:,2]*=girth
        V=pose(arms,legs)(V0);y=V[ids('body')][:,1].min();s.V=V-np.array([0,y+sink,0]);s.q=joints(s.V)
    # одежда: туловище, колени под полами и подол на полу — одной поверхностью
    def cloak(s,puff=.022,leg=.034,extra=(),tris=2000,vox=.0095,smooth=5,mat=0,legs=True):
        V=s.V;arm=WM[:,2:6].sum(1);lg=WM[:,6:12].sum(1)
        v,f,_=sub(V,lambda f:np.mean(arm[f])<.60 and np.mean(lg[f])<.75,('helper-tights',));v=relax(v+normals(v,f)*puff,f,6,.5);P=[(v,f)]
        if legs:
            for a in((6,7),(9,10)):
                g,h,_=sub(V,lambda f:np.mean(WM[f][:,list(a)].sum(1))>.35,('helper-tights',));g=relax(g+normals(g,h)*leg,h,5,.5);P.append((g,h))
        for k in'lr':
            c=s.q['sh_'+k]*.90+np.array([0,s.q['sh_'+k][1]*.10-.022,0]);r_=.080*s.h/1.7;P.append(rings([(c[1]-r_,r_*.3,r_*.3,c[0],c[2]),(c[1]-r_*.6,r_*.85,r_*.85,c[0],c[2]),(c[1],r_*1.05,r_*1.05,c[0],c[2]),(c[1]+r_*.6,r_*.85,r_*.85,c[0],c[2]),(c[1]+r_,r_*.3,r_*.3,c[0],c[2])],12))
        P+=list(extra);v,f=union(P,vox*s.h/1.7,smooth,tris);v[:,1]=np.maximum(v[:,1],0);s.put(v,f,0,mat);s.body_=(v,f);return s
    def sleeves(s,puff=.018,cuff=.02,tris=80,mat=0,upto=.965):
        n=len(s.P);Man.sleeves(s,puff,cuff,tris,mat,upto)
        for i,k in((n,'l'),(n+1,'r')):
            v,f,p,m,w=s.P[i];sh,el=s.q['sh_'+k],s.q['el_'+k];u=unit(el-sh);t=(v-sh)@u;c=sh*.90+np.array([0,sh[1]*.10-.022,0]);R=.080*s.h/1.7;d=v-c;L=np.linalg.norm(d,axis=1);g=np.clip((.060-t)/.045,0,1);g=g*g*(3-2*g);k_=np.where(L>R*.90,R*.90/np.maximum(L,1e-6),1);v=c+d*(1+(k_-1)*g)[:,None];lim=abs(sh[0])*.84;e=np.clip((.22-t)/.10,0,1)*np.maximum(0,lim-np.sign(sh[0])*v[:,0]);v[:,0]+=np.sign(sh[0])*e;s.P[i]=(v,f,p,m,w)
        return s
    def boots(s,tris=160,mat=6,puff=.012):
        V=s.V
        for k,p,b in(('l',4,(7,8)),('r',5,(10,11))):
            an=s.q['ankle_'+k];kn=s.q['knee_'+k];d=unit(kn-an);v,f,_=sub(V,lambda f:np.mean(WM[f][:,list(b)].sum(1))>.7 and np.mean((V[f]-an)@d)<.16*s.h/1.7,('helper-tights',));v=relax(v+normals(v,f)*puff,f,3,.5);v[:,1]=np.maximum(v[:,1],0);o=mk(v,f);caps(o);v,f=grab_mesh(o);drop(o);v,f=thin(v,f,tris);s.put(v,f,p,mat)
        return s
    # две кисти: 0 — раскрытая, 1 — держит; лишнюю прячет видеокарта (вещества 14 и 15)
    def fists(s,tris=190):
        for m,c in((14,(.55,.55)),(15,(2.0,2.0))):
            n=len(s.P);s.hands(tris,c)
            for i in range(n,len(s.P)):v,f,p,_,w=s.P[i];s.P[i]=(v,f,p,np.full(len(v),m),np.full(len(v),2.))
        return s
def yoke(s,out=.015,up=.55):
    # стоячий ворот вокруг наклонённой шеи: кольца по настоящему сечению шеи
    v,_,_=sub(s.V,lambda f:np.mean(WM[f][:,1])>.10);ny=s.q['neck'][1];sy=s.q['sh_l'][1];L=[]
    for q,(g,o) in zip((0,.35,.70,1.),((1.55,.020),(1.22,out+.004),(1.05,out),(1.0,out-.003))):
        y=sy+.018+(ny+(skull(s)['chin']-ny)*up-sy-.018)*q;i=(abs(v[:,1]-y)<.016)&(v[:,2]<skull(s)['cz']+.055)&(abs(v[:,0])<.075);u=v[i];cz=(u[:,2].max()+u[:,2].min())/2;L.append((y,.062*s.h/1.7*g+o,(u[:,2].max()-u[:,2].min())/2*min(g,1.15)+o,0,cz))
    print('ворот',[tuple(round(float(q),3) for q in l) for l in L]);return rings(L,26)
def lik(s,tris,at=.35):
    # голова: глазницы и полость рта внутри не нужны, зато веки, губы и нос остаются подробными; глаза — настоящие шары, ресницы — полоской по веку
    V=s.V;k=skull(s);H=s.h/1.7;m=crease(s);E=[s.V[ids('joint-%s-eye'%c)].mean(0) for c in'lr']
    def ok(f):
        p=V[f];c=p.mean(0)
        for e in E:
            if abs(c[0]-e[0])<.016*H and abs(c[1]-e[1])<.012*H and p[:,2].max()<e[2]+.008*H:return False
        return not(abs(c[0])<.024*H and abs(c[1]-m[1])<.022*H and k['cz']<p[:,2].max()<k['face']-.030*H)
    v,f,_=sub(V,lambda f:np.mean(WM[f][:,1])>at and ok(f));o=mk(v,f);caps(o);g=o.vertex_groups.new(name='w')
    for i,q in enumerate(o.data.vertices):
        p=np.array(q.co);d=min(np.hypot((abs(p[0])-abs(E[0][0]))/1.5,p[1]-E[0][1]),np.hypot(p[0]/1.5,p[1]-m[1]),np.hypot(p[0],(p[1]-(m[1]+E[0][1])/2)/1.4));ear=abs(p[0])>k['rx']*.90 and abs(p[2]-k['cz'])<.045*H and -.055*H<p[1]-E[0][1]<.022*H;jaw=p[2]>k['cz']-.005*H and p[1]<m[1]+.03*H and p[1]>k['chin']-.03*H;w=.09 if ear else (min(.42,.10+d/H*3.) if jaw else (1. if p[2]<k['cz']+.035*H else float(np.clip((d/H-.012)/.040,0,.8))));g.add([i],max(.04,w),'REPLACE')
    o.data.calc_loop_triangles();n=len(o.data.loop_triangles);d=o.modifiers.new('d','DECIMATE');d.vertex_group='w';d.vertex_group_factor=2.;d.use_collapse_triangulate=True;lo,hi=0.,1.
    for _ in range(12):
        d.ratio=(lo+hi)/2;bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data;e.calc_loop_triangles()
        if len(e.loop_triangles)>tris:hi=d.ratio
        else:lo=d.ratio
    v,f=grab_mesh(o);drop(o);s.put(v,f,1,2);s.eyeR=0
    for c in'lr':
        b=s.V[ids('helper-%s-eye'%c)];e=(b.max(0)+b.min(0))/2;R=float((b.max(0)-b.min(0))[0]/2);s.eyeR=R;n=[];q=[];a_,b_=11,9
        for j in range(b_+1):
            for i in range(a_+1):x=(i/a_-.5)*2*1.02;y=(j/b_-.5)*2*.72;d=unit([x,y,max(.35,1.35-.62*(x*x+y*y)**.5)]);n.append(e+d*R*1.012)
        for j in range(b_):
            for i in range(a_):t=j*(a_+1)+i;q.append([t,t+1,t+a_+2,t+a_+1])
        s.put(n,q,1,5)
        l=max([V[ids('helper-%s-eyelashes-%d'%(c,j))] for j in(1,2)],key=lambda t:t[:30,1].mean())[13:30];l=l[np.argsort(l[:,0])];sg=1 if e[0]>0 else -1;l=l[(l[:,0]-e[0])*sg>-.0078*H];l[1:-1]=(l[:-2]+2*l[1:-1]+l[2:])/4;l[1:-1]=(l[:-2]+2*l[1:-1]+l[2:])/4;n=[];q=[] # край верхнего века: тёмная полоска
        for i,p in enumerate(l):
            u=np.sin(np.pi*(.10+.80*i/(len(l)-1)));n+=[p+np.array([0,-.0005,.0004])*H,p+np.array([0,-.0005+.0016*u,.0004+.0014*u])*H]
        for i in range(len(l)-1):q.append([2*i,2*i+2,2*i+3,2*i+1])
        s.put(n,q,1,7)
    print('голова',n and len(f),'глаз R',round(s.eyeR*1000,1));return s
def nape(s,tris,at=.14):
    # голова вместе с шеей и началом плеч: край кожи уходит под ворот
    V=s.V;v,f,_=sub(V,lambda f:np.mean(WM[f][:,1])>at);o=mk(v,f);caps(o);v,f=grab_mesh(o);drop(o);v,f=thin(v,f,tris);s.put(v,f,1,2);return s
Man.lik=lik
def low_rings(rx,rz,cz,h=.06,n=40,a=.0,seed=1):
    # полы халата лежат на полу мягкими складками
    w=lambda t,u:1+a*(np.sin(5*t+seed)+.6*np.sin(9*t+seed*2.1)+.4*np.sin(14*t+seed*.7))
    return rings([(.0,rx,rz,0,cz),(h*.45,rx*1.01,rz*1.01,0,cz),(h,rx*.94,rz*.94,0,cz),(h*1.7,rx*.70,rz*.70,0,cz*.8)],n,wave=w)
def lap(s,w=.26,drop=.05):
    # полотно между колен: провисает от бедра к голени
    kl,kr=s.q['knee_l'],s.q['knee_r'];z=(kl[2]+kr[2])/2;y=(kl[1]+kr[1])/2;return rings([(.02,abs(kl[0])*.86,z*.78,0,z*.52),(y*.7,abs(kl[0])*.84,z*.74,0,z*.50),(y+.035,abs(kl[0])*.70,z*.60,0,z*.44),(y+.085,abs(kl[0])*.42,z*.38,0,z*.26)],30)
# ---------- головы и уборы
def crease(s):
    # где на самом деле смыкаются губы: луч спереди, самое глубокое место между верхней и нижней губой
    v,f,_=sub(s.V,lambda f:np.mean(WM[f][:,1])>.9);t=BVHTree.FromPolygons([Vector(p) for p in v],[tuple(int(i) for i in p) for p in f]);e=s.V[ids('joint-l-eye')].mean(0)[1];n=s.V[ids('joint-mouth')].mean(0)[1];H=skull(s)['hh'];R=[]
    for x in(.0005,.006,.010,.014):
        Y=np.arange(n-.10*H,n-.26*H,-.0005);Z=np.array([h[0][2] if (h:=t.ray_cast(Vector((x,float(y),1.)),Vector((0,0,-1.)),2.))[0] is not None else 0. for y in Y]);d=np.array([min(Z[max(0,i-14):i+1].max(),Z[i:i+15].max())-Z[i] for i in range(len(Z))]);R.append(Y[int(np.argmax(np.minimum(d,.02)))])
    return np.array([0.,float(np.median(R)),skull(s)['face']])
# вещества: 0 халат, платье; 1 отделка; 2 кожа; 3 тёмный волос и мех; 4 белая ткань; 6 сапоги, мәсі; 8 серебро; 9 седина; 14, 15 кисти; 16 тақия; 17 мех бөріка; 18 верх бөріка; 19 войлочный қалпақ; 20 косы, волосы; 21 кончики перьев
def smooth(s,i,it=2,k=.4):v,f,p,m,w=s.P[i];s.P[i]=(relax(v,f,it,k),f,p,m,w)
def takiya(s,mat=16,n=30):
    k=skull(s);b=k['top']-.33*k['hh'];h=k['hh'];x,z,c=k['rx'],k['rz'],k['cz']
    s.put(*rings([(b-.01*h,x*1.045,z*1.03,0,c),(b,x*1.075,z*1.055,0,c),(b+.13*h,x*1.085,z*1.06,0,c),(b+.20*h,x*1.05,z*1.03,0,c),(k['top']+.005*h,x*.80,z*.79,0,c),(k['top']+.045*h,x*.45,z*.45,0,c),(k['top']+.058*h,x*.12,z*.12,0,c)],n),1,mat);return s
def borik(s,n=34):
    k=skull(s);b=k['top']-.40*k['hh'];h=k['hh'];x,z,c=k['rx'],k['rz'],k['cz'];r=np.random.default_rng(4)
    v,f=rings([(b-.02*h,x*1.05,z*1.04,0,c),(b-.01*h,x*1.24,z*1.18,0,c),(b+.08*h,x*1.36,z*1.28,0,c),(b+.18*h,x*1.37,z*1.29,0,c),(b+.27*h,x*1.26,z*1.19,0,c),(b+.31*h,x*1.08,z*1.05,0,c)],n);v=v+r.normal(0,.0022,v.shape);s.put(v,f,1,17)
    s.put(*rings([(b+.22*h,x*1.14,z*1.10,0,c),(b+.36*h,x*1.10,z*1.06,0,c),(k['top']+.02,x*.86,z*.84,0,c-.004),(k['top']+.055,x*.50,z*.49,0,c-.006),(k['top']+.075,x*.12,z*.12,0,c-.006)],n),1,18);return s
def kalpak(s,n=30):
    k=skull(s);b=k['top']-.36*k['hh'];h=k['hh'];x,z,c=k['rx'],k['rz'],k['cz']
    s.put(*rings([(b-.02*h,x*1.06,z*1.04,0,c),(b-.03*h,x*1.40,z*1.34,0,c),(b+.05*h,x*1.46,z*1.40,0,c),(b+.15*h,x*1.44,z*1.38,0,c),(b+.16*h,x*1.18,z*1.14,0,c),(b+.30*h,x*1.08,z*1.05,0,c),(b+.46*h,x*.96,z*.93,0,c),(k['top']+.12*h,x*.62,z*.60,0,c),(k['top']+.24*h,x*.22,z*.22,0,c),(k['top']+.28*h,x*.05,z*.05,0,c)],n),1,19);return s
def boroda(s,mat=9,long=1.0,n=26):
    k=skull(s);h=k['hh'];x,c=k['rx'],k['cz'];f=k['face'];y=k['chin'];w=lambda t,u:1+.10*(1-u)*np.sin(6*t+7*u)+.07*(1-u*.5)*np.sin(15*t+5*u)
    v,g=rings([(y-.50*h*long,.004,.004,.006,f-.030),(y-.475*h*long,x*.16,.012,.005,f-.029),(y-.40*h*long,x*.33,.021,.003,f-.028),(y-.28*h*long,x*.48,.030,.001,f-.030),(y-.15*h*long,x*.60,.037,0,f-.035),(y-.03*h,x*.71,.043,0,f-.043),(y+.08*h,x*.81,.046,0,f-.051),(y+.17*h,x*.89,.041,0,f-.057),(y+.26*h,x*.93,.028,0,f-.061),(y+.33*h,x*.93,.014,0,f-.064)],n,wave=w);ww_=np.ones(len(v));ww_[:n*10]=np.repeat([1,1,1,1,1,1,1,.86,.46,.0],n);ww_[-1]=0;s.put(v,g,1,mat,ww_) # край бороды на щеках сходит на нет
    m=crease(s);V=s.V[[q for q in ids('body') if WM[q,1]>.9]];S=s.h/1.66
    def skin(px,py):
        i=(abs(V[:,0]-px)<.010)&(abs(V[:,1]-py)<.010)&(V[:,2]>c);return V[i,2].max() if i.any() else f-.02
    for g_ in(-1,1):
        P=[(g_*.0006,m[1]+.0165*S),(g_*.012*S,m[1]+.0160*S),(g_*.024*S,m[1]+.0085*S),(g_*.034*S,m[1]-.0070*S),(g_*.040*S,m[1]-.0260*S)];R=[.0040,.0058,.0062,.0054,.0025]
        P=[np.array([a_,b_,skin(a_,b_)+.0015]) for a_,b_ in P];VV=[];F=[];mm=7
        for q,p in enumerate(P):
            d=unit(P[min(4,q+1)]-P[max(0,q-1)]);e=unit(np.cross(d,[0,0,1.]));u=np.cross(e,d)
            for i in range(mm):t=2*np.pi*i/mm;VV.append(p+(e*np.cos(t)+u*np.sin(t)*.75)*R[q]*s.h/1.6)
        for q in range(4):
            for i in range(mm):a_=q*mm+i;b_=q*mm+(i+1)%mm;F.append([a_,b_,b_+mm,a_+mm])
        F.append(list(range(mm)));F.append([4*mm+i for i in range(mm)]);s.put(VV,F,1,mat,np.ones(len(VV)))
    return s
def kimeshek(s,drop=.135,back=.20,turban=1.0,n=44,rim=1,up=.0):
    k=skull(s);h=k['hh'];x,z,c=k['rx'],k['rz'],k['cz'];ny=s.q['neck'][1];sl=s.q['sh_l'];sw=abs(sl[0]);sy=sl[1];sz=sl[2];br=k['top']-(.355-up)*h;H=s.h/1.6
    w=lambda t,u:1+(1-u)**2*.035*(np.sin(7*t+.8)+.7*np.sin(12*t+2))
    y0,y1=k['chin']-.02*h,br+.005*h
    L=[(sy-drop,sw+.088*H,.158*H,0,sz+.022),(sy-drop*.62,sw+.090*H,.156*H,0,sz+.016),(sy-.018*H,sw+.080*H,.142*H,0,sz+.006),(sy+.028*H,sw+.050*H,.124*H,0,sz),(sy+.062*H,sw*.86,.104*H,0,sz+.002),(ny+.004*H,x*1.86,z*1.06,0,c-.012),(y0-.05*h,x*1.52,z*1.05,0,c-.004)]
    L+=[(y0+(y1-y0)*q,x*(1.10+.035*np.sin(np.pi*q)+.28*(1-q)**2.6),z*(1.015+.035*np.sin(np.pi*q)),0,c-.002) for q in(.0,.04,.12,.24,.38,.52,.66,.80,.91,.975,1.)]+[(y1+.02*h,x*1.11,z*1.05,0,c),(k['top']-.12*h,x*1.01,z*.97,0,c),(k['top']+.03*h,x*.5,z*.5,0,c)]
    op=lambda y:0. if y<=y0+1e-6 or y>=y1-1e-6 else np.radians(52)*(1-abs(2*(y-y0)/(y1-y0)-1)**2.4)**.5
    V=[];F=[];m=n+1
    for j,(y,rx,rz,cx,cz) in enumerate(L):
        a0=op(y)
        for i in range(m):t=a0+(2*np.pi-2*a0)*i/n;q=w(t,j/(len(L)-1));bk_=1+.50*float(np.clip((y1-y)/(y1-ny),0,1))**1.6*float(np.clip((y-sy+.01)/.05,0,1))*max(0.,-np.cos(t));V.append((cx+np.sin(t)*rx*q,y,cz+np.cos(t)*rz*q*bk_)) # сзади платок спадает к плечам полого, а не облегает шею
    for j in range(len(L)-1):
        for i in range(n):a=j*m+i;F.append([a,a+1,a+1+m,a+m])
        if op(L[j][0])==0 and op(L[j+1][0])==0:F.append([j*m+n,j*m,j*m+m,j*m+n+m])
    v=np.array(V);t=np.arctan2(v[:,0],v[:,2]-c);low=np.clip((sy+.02-v[:,1])/drop,0,1);bk=np.clip(-np.cos(t),0,1);fr=np.clip(np.cos(t),0,1)**3;v[:,1]-=low*(bk*(back-drop)+fr*.045)
    s.put(v,F,0,4);s.P[-1]=(s.P[-1][0],s.P[-1][1],np.where(v[:,1]>ny-.01,1,0),s.P[-1][3],s.P[-1][4])
    # кант вокруг лица
    E=[];lv=[q for q in range(len(L)) if y0-1e-6<=L[q][0]<=y1+1e-6]
    for q in lv:E.append(v[q*m])
    for q in lv[::-1][1:-1]:E.append(v[q*m+n])
    E=np.array(E);G=[];Q=[];mm=6;cc=E.mean(0)
    for q,p in enumerate(E):
        d=unit(E[(q+1)%len(E)]-E[q-1]);o=unit(p-np.array([0,p[1],c]));u=np.cross(d,o)
        for i in range(mm):a=2*np.pi*i/mm;G.append(p+(o*np.cos(a)+u*np.sin(a))*.0052)
    for q in range(len(E)):
        for i in range(mm):a=q*mm+i;b=q*mm+(i+1)%mm;e=((q+1)%len(E))*mm;Q.append([a,b,e+(i+1)%mm,e+i])
    s.put(G,Q,1,rim)
    ys=np.array([l[0] for l in L]);RX=np.array([l[1] for l in L]);RZ=np.array([l[2] for l in L]);CZ=np.array([l[4] for l in L])
    for i,(vv,ff,p,mt,ww) in enumerate(s.P[:-2]):
        if p[0] in(0,2,3) and mt[0]==0:
            dz=vv[:,2]-np.interp(vv[:,1],ys,CZ);bk_=np.clip(-dz/.12,0,1);y_=vv[:,1]+(back-drop)*bk_*np.clip((sy+.02-vv[:,1])/drop,0,1);on=y_>sy-drop+.012;a_=np.interp(vv[:,1],ys,RX)*.955;b_=np.interp(vv[:,1],ys,RZ)*.955
            if p[0]==0:s.P[i]=(vv,[g for g in ff if not all(y_[list(g)]>sy-drop+.045)],p,mt,ww)
            q=np.sqrt((vv[:,0]/a_)**2+(dz/b_)**2);k_=np.where(on&(q>1),1/np.maximum(q,1e-6),1);vv[:,0]*=k_;vv[:,2]=vv[:,2]-dz+dz*k_
    # уши и затылок — под платком
    for i,(vv,ff,p,mt,ww) in enumerate(s.P[:-2]):
        if p[0]==1 and mt[0]==2:
            dz=vv[:,2]-c;t_=np.abs(np.arctan2(vv[:,0],dz));a_=x*1.10*.945;b_=z*1.015*.945;q=np.sqrt((vv[:,0]/a_)**2+(dz/b_)**2);lm=np.array([op(float(y_)) for y_ in vv[:,1]])-np.radians(2);k_=np.where((q>1)&(t_>lm)&(vv[:,1]>y0-.06*h),1/np.maximum(q,1e-6),1);vv[:,0]*=k_;vv[:,2]=c+dz*k_
    if turban:
        u=turban;wt=lambda t,q:1+.018*np.sin(3*t+9*q)
        s.put(*rings([(br-.03*h,x*1.10,z*1.06,0,c),(br+.0*h,x*1.30,z*1.23,0,c),(br+.09*h,x*(1.33+.09*u),z*(1.26+.08*u),0,c),(br+.20*h,x*(1.32+.12*u),z*(1.25+.10*u),0,c-.003),(br+.31*h,x*(1.28+.08*u),z*(1.21+.07*u),0,c-.006),(br+.40*h,x*1.12,z*1.07,0,c-.006),(br+.45*h,x*.96,z*.93,0,c-.006),(k['top']+.09*h,x*.5,z*.5,0,c-.004),(k['top']+.11*h,x*.1,z*.1,0,c-.004)],n,wave=wt),1,4)
    return s
def braids(s,front=True,mat=20,r=.0135,long=.50):
    k=skull(s);x,c,h=k['rx'],k['cz'],k['hh']
    # волосы на прямой пробор: спереди открывают лицо, уши закрыты; край плавный
    R=[(.02,.96,.80,-.10,78),(.10,1.02,.90,-.07,70),(.22,1.065,.98,-.04,63),(.36,1.085,1.02,-.02,58),(.50,1.09,1.04,-.01,53),(.63,1.08,1.045,0,46),(.75,1.06,1.03,0,36),(.86,1.03,1.01,0,22)];z=k['rz'];V=[];F=[];m=31
    for g_,a_,b_,o_,t_ in R:
        a0=np.radians(t_)
        for i in range(m):
            t=a0+(2*np.pi-2*a0)*i/(m-1);e=1-.035*np.exp(-min(i,m-1-i)/1.2);V.append((np.sin(t)*x*a_*e,k['chin']+g_*h,c+z*o_+np.cos(t)*z*b_*e))
    for j in range(len(R)-1):
        for i in range(m-1):a=j*m+i;F.append([a,a+1,a+1+m,a+m])
    s.put(V,F,1,mat);gy=[k['chin']+r_[0]*h for r_ in R]
    for i,(vv,ff,p,mt,ww) in enumerate(s.P):
        if p[0]==1 and mt[0]==2:
            dz=vv[:,2]-c;t_=np.abs(np.arctan2(vv[:,0],dz));lm=np.radians(np.interp(vv[:,1],gy,[r_[4] for r_ in R]))+np.radians(3);a_=np.interp(vv[:,1],gy,[r_[1] for r_ in R])*x*.955;b_=np.interp(vv[:,1],gy,[r_[2] for r_ in R])*z*.955;q=np.sqrt((vv[:,0]/a_)**2+(dz/b_)**2);k_=np.where((q>1)&(t_>lm)&(vv[:,1]>gy[0]),1/np.maximum(q,1e-6),1);vv[:,0]*=k_;vv[:,2]=c+dz*k_
    sy=s.q['sh_l'][1]
    for g in(-1,1):
        P=[(g*x*1.0,k['chin']+.14*h,c-.012),(g*x*1.12,k['chin']-.10*h,c+.018),(g*x*1.10,sy+.01,s.q['sh_l'][2]+.085),(g*x*1.02,sy-long*.42,s.q['sh_l'][2]+.112),(g*x*.96,sy-long*.80,s.q['sh_l'][2]+.105)] if front else [(g*x*.9,k['chin']+.14*h,c-.05),(g*x*.8,sy+.02,s.q['sh_l'][2]-.10),(g*x*.7,sy-long*.5,s.q['sh_l'][2]-.135),(g*x*.62,sy-long,s.q['sh_l'][2]-.12)]
        P=[np.array(p) for p in P]
        # коса: утолщения одно за другим
        seg=[];n=len(P)-1;T=np.linspace(0,n,26)
        for q,t in enumerate(T):
            i=min(n-1,int(t));u=t-i;a=P[max(0,i-1)];b=P[i];d=P[i+1];e=P[min(n,i+2)];seg.append(.5*((2*b)+(-a+d)*u+(2*a-5*b+4*d-e)*u*u+(-a+3*b-3*d+e)*u**3))
        seg=np.array(seg);V=[];F=[];m=8
        for q,p in enumerate(seg):
            d=unit(seg[min(len(seg)-1,q+1)]-seg[max(0,q-1)]);e=unit(np.cross(d,[0,0,1.]));w=np.cross(e,d);rr=r*(1+.24*np.cos(q*np.pi))*(1-.35*q/len(seg))
            for i in range(m):a=2*np.pi*i/m;V.append(p+(e*np.cos(a)+w*np.sin(a)*.8)*rr)
        for q in range(len(seg)-1):
            for i in range(m):a=q*m+i;b=q*m+(i+1)%m;F.append([a,b,b+m,a+m])
        F.append([(len(seg)-1)*m+i for i in range(m)]);s.put(V,F,0,mat);v,f,p,mt,ww=s.P[-1];s.P[-1]=(v,f,np.where(v[:,1]>k['chin']-.02*h,1,0),mt,ww)
        s.put(*rod(seg[-1]+[0,.006,0],seg[-1]-[0,.035,0],.007,.013,8),0,8)
    return s
def belt(s,at=.35,mat=22,h=.050,out=.006,n=48):
    v,f=s.body_;y=s.q['hip_l'][1]+(s.q['sh_l'][1]-s.q['hip_l'][1])*at;L=[]
    for q in(-.5,-.42,.42,.5):
        yy=y+q*h;t=BVHTree.FromPolygons([Vector(p) for p in v],[tuple(p) for p in f]);c=np.array([0,yy,s.q['sp'][2]]);o=out*(1 if abs(q)<.45 else .1);R=[]
        for i in range(n):
            a=2*np.pi*i/n;d=np.array([np.sin(a),0,np.cos(a)]);hit=t.ray_cast(Vector(c),Vector(d),.6)[0];R.append(np.array(hit)+d*o if hit is not None else c+d*.13)
        L.append(R)
    V=np.array(L).reshape(-1,3);F=[]
    for j in range(3):
        for i in range(n):a=j*n+i;b=j*n+(i+1)%n;F.append([a,b,b+n,a+n])
    s.put(V,F,0,mat);s.belt=float(y);return s
# ---------- сами люди
# старики: не предельная старость MakeHuman, а помягче — иначе нос висит крючком и лицо расплывается
def mild(g,k):return[(f'asian-{g}-old',k),(f'asian-{g}-young',1-k),(f'universal-{g}-old-averagemuscle-averageweight',k),(f'universal-{g}-young-averagemuscle-averageweight',1-k)]
def soften(s,nose=.80,wide=.90,lift=.0025,eyes=1.12):
    # нос короче и уже, глаза чуть шире открыты; всё плавно, без швов
    V=s.V;k=skull(s);m=crease(s);e=s.V[ids('joint-l-eye')].mean(0);H=s.h/1.7;b=[i for i in ids('body') if WM[i,1]>.9];y0,y1=m[1]+.012*H,e[1]+.004*H;base=k['face']-.034*H
    for i in b:
        x,y,z=V[i];t=(y-y0)/(y1-y0)
        if -.25<t<1.05 and z>base and abs(x)<.034*H:
            w=np.clip((t+.25)/.35,0,1)*np.clip((1.05-t)/.35,0,1)*np.clip((.034*H-abs(x))/(.016*H),0,1);w=w*w*(3-2*w);V[i,2]=base+(z-base)*(1-(1-nose)*w);V[i,0]=x*(1-(1-wide)*w);V[i,1]=y+lift*w*np.clip(1-abs(t-.25)/.5,0,1)
        for sg in(-1,1):
            dx=(x-sg*e[0])/(.021*H);dy=(y-e[1])/(.013*H);q=dx*dx+dy*dy
            if q<1 and z>e[2]-.004:V[i,1]=e[1]+(V[i,1]-e[1])*(1+(eyes-1)*(1-q))
    return s
def er():
    s=Sit(YM,1.72);s.cloak(.026,.036,[low_rings(.255,.215,.02,.055,a=.05),lap(s)],2300).sleeves(.022,.030,300).fists(210).boots().lik(2700);cuffs(s,1,.056,.036);belt(s);takiya(s);borik(s);return s
def qart():
    s=Sit(mild('male',.62),1.66,arms={'l':((.34,-.88,.32),(-.30,-.40,.86)),'r':((-.34,-.88,.32),(.30,-.40,.86))},girth=1.05);soften(s,.90,.94,.001,1.10);s.cloak(.034,.040,[low_rings(.285,.24,.02,.06,a=.05,seed=2),lap(s),yoke(s)],2400).sleeves(.026,.036,300).fists(210).boots();s.lik(3000,.14);belt(s);boroda(s,long=.9);cuffs(s,1,.060,.032);takiya(s);borik(s);kalpak(s);return s
def skirt(s,rx,rz,cz,h,a=.05,seed=1):
    return rings([(.0,rx,rz,0,cz),(.035,rx*1.0,rz*1.0,0,cz),(h*.45,rx*.86,rz*.88,0,cz*.92),(h*.8,rx*.66,rz*.70,0,cz*.72),(h,rx*.44,rz*.50,0,cz*.45)],44,wave=lambda t,u:1+a*(1-u)*(np.sin(6*t+seed)+.6*np.sin(11*t+seed*2.1)+.35*np.sin(17*t+seed)))
def kelin():
    s=Sit(YF,1.60,TIZE);s.cloak(.018,.030,[skirt(s,.315,.33,.105,.235)],2400).sleeves(.020,.038,300).fists(200).lik(2700);belt(s,.42,out=.004);cuffs(s,1,.058,.034);kimeshek(s,.115,.17,.75);return s
TIK={'l':((.10,-1.,.04),(.04,-.06,-1.),(0,-.3,-1.)),'r':((-.10,-1.,.04),(-.04,-.06,-1.),(0,-.3,-1.))}
def kelin2():
    s=Sit(YF,1.60,TIK);y=s.q['sp'][1]-.03;s.cloak(.018,.022,[rings([(.0,.27,.30,0,-.045),(.03,.275,.305,0,-.045),(.16,.245,.265,0,-.03),(.34,.205,.205,0,-.012),(y*.86,.150,.135,0,.0)],44,wave=lambda t,u:1+.06*(1-u)*(np.sin(6*t+1)+.6*np.sin(11*t+2)+.35*np.sin(17*t+4)))],2200).sleeves(.020,.038,300).fists(200).lik(2700);belt(s,.42,out=.004);cuffs(s,1,.058,.034);kimeshek(s,.115,.17,.75);return s
def aje():
    s=Sit(mild('female',.52),1.55,{'l':((.36,-.06,.93),(-.30,-.14,-.94),(0,-.2,-1.)),'r':((-.36,-.06,.93),(.30,-.14,-.94),(0,-.2,-1.))},girth=1.10);soften(s,.80,.88,.002,1.10);s.cloak(.032,.036,[skirt(s,.345,.345,.10,.25,seed=3)],2400).sleeves(.024,.040,300).fists(200).lik(2700);cuffs(s,1,.060,.034);kimeshek(s,.150,.24,1.35,up=.03);return s
def qyz():
    s=Sit(kid('female',.74),1.18,TIZE);s.cloak(.014,.022,[skirt(s,.235,.245,.08,.17,seed=5)],1900).sleeves(.015,.028,240).fists(170).lik(2550);belt(s,.42,h=.034,out=.004);cuffs(s,1,.042,.026);braids(s);takiya(s)
    k=skull(s);h=k['hh']
    for i in range(7):a=(i-3)*.20;s.put(*rod((np.sin(a)*.010,k['top']+.03*h,k['cz']+(np.cos(a)-1)*.01),(np.sin(a)*.060,k['top']+.03*h+np.cos(a)*.105,k['cz']-.018-.012*(i%2)),.006,.013,6),1,21)
    return s
def bala():
    s=Sit(kid('male',.72),1.16);s.cloak(.018,.024,[low_rings(.175,.150,.015,.04,a=.05,seed=3),lap(s)],1900).sleeves(.016,.022,240).fists(170).boots(120).lik(2550);belt(s,h=.036);cuffs(s,1,.042,.026);k=skull(s)
    # айдар: прядь на темени
    s.put(*rings([(k['top']-.12*k['hh'],k['rx']*.30,k['rz']*.22,0,k['cz']+k['rz']*.66),(k['top']-.03*k['hh'],k['rx']*.34,k['rz']*.28,0,k['cz']+k['rz']*.58),(k['top']+.035*k['hh'],k['rx']*.18,k['rz']*.16,0,k['cz']+k['rz']*.50),(k['top']+.05*k['hh'],k['rx']*.04,k['rz']*.04,0,k['cz']+k['rz']*.46)],14),1,23);takiya(s);borik(s);return s
def bope(): # младенец: лицо и спелёнутое тельце, лежит головой к -z; кладём его в бесік
    s=Man([('asian-male-baby',1),('universal-male-baby-averagemuscle-averageweight',1)],.62,arms=lambda V:V);k=skull(s);s.lik(1300);h=k['hh'];x,z,c=k['rx'],k['rz'],k['cz'];y=k['chin']
    v,f=rings([(y-.36,.030,.026,0,c-.01),(y-.33,.052,.044,0,c-.01),(y-.22,.082,.066,0,c-.008),(y-.10,.096,.078,0,c-.006),(y-.02,.080,.070,0,c-.004),(y+.02*h,x*1.02,z*.98,0,c-.004),(y+.22*h,x*1.10,z*1.04,0,c),(y+.48*h,x*1.12,z*1.07,0,c),(k['top']-.12*h,x*1.03,z*1.0,0,c),(k['top']+.02*h,x*.6,z*.6,0,c),(k['top']+.035*h,x*.12,z*.12,0,c)],30);keep=[]
    for q in f:
        m=v[q].mean(0);a=np.arctan2(m[0],m[2]-c)
        if abs(a)<np.radians(56) and y-.0*h<m[1]<k['top']-.26*h:continue
        keep.append(q)
    s.put(v,keep,1,4);return s
ALL=dict(er=er,qart=qart,kelin=kelin,kelin2=kelin2,aje=aje,qyz=qyz,bala=bala,bope=bope)
COL.update({10:(.2,.1,.3),14:(.55,.34,.22),15:(.4,.2,.1),16:(.35,.05,.08),17:(.10,.06,.04),18:(.12,.20,.40),19:(.82,.80,.74),20:(.04,.03,.025),21:(.9,.88,.84),22:(.16,.09,.05),23:(.04,.03,.025)})
if __name__=='__main__':
    for n in sys.argv[1:] or list(ALL):
        bpy.ops.wm.read_factory_settings(use_empty=True);s=ALL[n]();V,F,part,mat,w=join(s);print(n,'вершин',len(V),'треугольников',len(F),flush=True)
        pickle.dump(dict(V=V,F=F,part=part,mat=mat,w=w,q=s.q,h=s.h,k=skull(s),belt=getattr(s,'belt',0.),eyes=[s.V[ids('joint-%s-eye'%c)].mean(0) for c in'lr'],mouth=crease(s),eyeR=s.eyeR),open(f'/home/claude/uy/kisi/{n}.pkl','wb'))
        if os.environ.get('NOPIC'):continue
        hide={'er':(15,17,18),'qart':(15,16,17,18),'kelin':(15,),'kelin2':(15,),'aje':(15,),'qyz':(15,),'bala':(15,17,18)}.get(n,());F=[f for f in F if mat[f[0]] not in hide]
        scene(520,520,20);add(n,V,F,colors=np.array([COL[m] for m in mat]));t=s.q['neck'][1]*.62;shoot(f'pre/{n}_0.png',22,12,2.7,t);shoot(f'pre/{n}_1.png',115,14,2.7,t);shoot(f'pre/{n}_2.png',8,4,1.15,(s.q['neck'][1]+s.q['head'][1])/2+.04)
