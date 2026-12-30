# төбет, тазы, мысық: сетка, веса, развёртка, шерсть полотнами и лист масок для окраса
from ittor import *
from dene import simple,snug,grad
from geo import outward
from geo import occlude,normals,tree,V3
import numpy as np
from scipy import ndimage as nd
MAKE=dict(tobet=tobet,tazy=tazy,mysyq=mysyq);STEP=dict(tobet=.0052,tazy=.0042,mysyq=.0022)
_R=np.random.default_rng(11);_G=nd.gaussian_filter(_R.random((48,48,48)),1.,mode='wrap');_G=(_G-_G.mean())/_G.std()
def noise(P,f,s=0.):
    """мягкий шум, среднее 0, разброс около 1"""
    q=(np.asarray(P)*f+np.array([.31,.77,.13])*(s*17+3))%48;return nd.map_coordinates(_G,q.T,order=1,mode='grid-wrap')
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def piece(P,T,W,isl):return dict(P=np.array(P,float),T=np.array(T,int),W=W,isl=np.full(len(P),isl))
def tail_tube(r,b,breed,lod):
    """хвост отдельной трубкой: в покое он висит у самых ног и не должен с ними срастись"""
    p=lambda n:r.pivot[ID[n]];t=[p('Tail%d'%i) for i in(1,2,3,4,5)];k=dict(tobet=(V(0,.030,.075),V(0,.012,.030)),tazy=(V(0,.026,.060),V(0,.010,.022)),mysyq=(V(0,.010,.026),V(0,.005,.010)))[breed];C=np.array([t[0]+k[0],t[0]+k[1]]+t+[b.tip]);R=np.array(dict(tobet=[.030,.036,.038,.043,.047,.045,.036,.008],tazy=[.018,.0190,.0160,.0122,.0102,.0086,.0070,.0028],mysyq=[.0110,.0125,.0116,.0108,.0104,.0099,.0092,.0030])[breed]);B=['wolfhound','wolfhound','Tail1','Tail2','Tail3','Tail4','Tail5','Tail5']
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];n=(13 if breed!='tazy' else 15) if not lod else 6;m=(7 if breed=='tobet' else 6) if not lod else 4;s=np.linspace(0,d[-1],n);s[-2]=d[-1]-R[-2]*.6;P=[];T=[];W=[];U=[]
    for i,x in enumerate(s):
        j=min(len(d)-2,int(np.searchsorted(d,x,side='right')-1));f=(x-d[j])/(d[j+1]-d[j]);c=C[j]*(1-f)+C[j+1]*f;q=C[min(j+1,len(C)-1)]-C[j];q=q/np.linalg.norm(q);u=np.cross(V(1,0,0),q);u/=np.linalg.norm(u);rr=np.interp(x,d,R)
        # вес плавно переходит с кости на кость около сустава
        w={};f2=ss(.0,1.,f);w[ID[B[j]]]=w.get(ID[B[j]],0)+1-f2;w[ID[B[j+1]]]=w.get(ID[B[j+1]],0)+f2
        for a in range(m):an=a/m*2*np.pi;P.append(c+V(1,0,0)*np.cos(an)*rr*.92+u*np.sin(an)*rr);W.append([(k_,v) for k_,v in w.items() if v>.02] or [(ID[B[j]],1.)]);U.append((x/d[-1],a/m))
    for i in range(n-1):
        for a in range(m):b_=(a+1)%m;A=i*m;T+=[[A+a,A+b_,A+m+a],[A+b_,A+m+b_,A+m+a]]
    k_=len(P);P.append(C[-1]);W.append([(ID['Tail5'],1.)]);T+=[[(n-1)*m+a,(n-1)*m+(a+1)%m,k_] for a in range(m)];o=piece(P,T,W,2);return outward(o)
def body(breed,lod=0):
    r=frame(breed);b=MAKE[breed](r);H=r.pivot[ID['Head']];jaw=[b.L[i] for i in b.jaw];tl=[p for p in b.L if p.kind=='tube' and p.chain[-1]=='Tail5'];rest=[p for p in b.L if p not in jaw and p not in tl];full=b.L;g=dict(tobet=1.,tazy=.92,mysyq=.42)[breed]
    b.L=rest;P,T=b.skin(STEP[breed],pad=.03*g);n=(dict(tobet=1500,tazy=1560,mysyq=1180) if not lod else dict(tobet=420,tazy=440,mysyq=300))[breed];paws=[r.pivot[ID[k]]*V(1,0,1)+V(0,.02*g,.012*g) for k in('FrontToe_L','FrontToe_R','BackToe_L','BackToe_R')]
    hc=H+V(0,.012,.100)*(1 if breed!='mysyq' else .36);foc=[(hc,dict(tobet=.20,tazy=.17,mysyq=.062)[breed],2.0 if not lod else 1.5)]+[(p,dict(tobet=.075,tazy=.05,mysyq=.026)[breed],1.35) for p in paws];P,T=simple(P,T,n,foc);P=snug(b,P,rest);W=b.weights(P,ID);main=outward(dict(piece(P,T,W,0)))
    b.L=jaw;P,T=b.skin(STEP[breed]*.6,pad=.012*g);P,T=simple(P,T,92 if not lod else 26);c=np.array([p.piv for p in []]) if False else None;yc=np.interp(P[:,2],*zip(*sorted((float(z),float(y)) for _,y,z in jaw_line(breed,H))));rr=dict(tobet=.030,tazy=.0105,mysyq=.0080)[breed];P[:,1]=np.minimum(P[:,1],yc+rr*.35);jw=outward(piece(P,T,[[(ID['Jaw2'],1.)]]*len(P),0));b.L=full
    return r,b,main,jw,tail_tube(r,b,breed,lod)
def jaw_line(breed,H):return[H+q for q in dict(tobet=[V(0,-.044,.048),V(0,-.0525,.105),V(0,-.0540,.166)],tazy=[V(0,-.018,.050),V(0,-.0235,.115),V(0,-.0275,.186)],mysyq=[V(0,-.0160,.0240),V(0,-.0178,.0500)])[breed]]
def join_(L):
    o=0;T=[]
    for m in L:T.append(m['T']+o);o+=len(m['P'])
    return dict(P=np.vstack([m['P'] for m in L]),T=np.vstack(T),W=sum([list(m['W']) for m in L],[]),isl=np.hstack([m['isl'] for m in L]))
if __name__=='__main__':
    import time;from vid import view
    L=[]
    for n in MAKE:
        for l in(0,1):
            t=time.time();r,b,m,j,tl=body(n,l);a=join_([m,j,tl]);print(n,l,'тело',len(m['T']),'челюсть',len(j['T']),'хвост',len(tl['T']),'точек',len(a['P']),round(time.time()-t,1),'с',flush=True);L.append((f'{n}{l}',a,r.pivot[ID['Head']]))
    from PIL import Image
    S=[]
    for n,a,H in L:
        c=n.startswith('mysyq');f=f'/home/claude/mal/pre/_b{n}.jpg'
        if c:view([(n,a)],f,eyes=((.95,.24,.0),(.52,.32,.66),(.20,H[1]+.04,H[2]+.29),(0,H[1]+.015,H[2]+.38)),at=(0,.155,-.02),lens=70)
        else:view([(n,a)],f,eyes=((2.3,.75,.02),(1.35,.85,1.75),(.58,H[1]+.12,H[2]+.72),(0,H[1]+.03,H[2]+1.05)),lens=60)
        S.append(Image.open(f))
    W=Image.new('RGB',(2080,430*len(S)));[W.paste(x,(0,430*i)) for i,x in enumerate(S)];W.save('/home/claude/mal/pre/ittor1.jpg',quality=88)
