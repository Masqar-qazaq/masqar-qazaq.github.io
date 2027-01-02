# асық: таранная кость овцы. Форма — по размерам настоящей кости (длина 30 мм, ширина 19.5, толщина 17) и снимкам четырёх её положений.
# x — вдоль кости (минус — верхний блок, плюс — нижняя головка), y — передняя сторона со впадиной (шік), минус y — гладкая выпуклая (бүк), z — бока: алшы и тәйке
import numpy as np,json,sys
from skimage.measure import marching_cubes
import pyfqmr
smin=lambda a,b,k:(lambda h:b*(1-h)+a*h-k*h*(1-h))(np.clip(.5+.5*(b-a)/k,0,1))
smax=lambda a,b,k:-smin(-a,-b,k)
# диск: ось вдоль z, скруглённый край
def disc(x,y,z,cx,cy,r,z0,z1,e):
    d=np.hypot(x-cx,y-cy)-(r-e);h=np.abs(z-(z0+z1)/2)-((z1-z0)/2-e)
    return np.minimum(np.maximum(d,h),0)+np.hypot(np.maximum(d,0),np.maximum(h,0))-e
def ell(x,y,z,c,r):
    q=np.sqrt(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2);g=np.sqrt(((x-c[0])/r[0]**2)**2+((y-c[1])/r[1]**2)**2+((z-c[2])/r[2]**2)**2)+1e-9
    return q*(q-1)/g
def rbox(x,y,z,c,h,e):
    X,Y,Z=np.abs(x-c[0])-h[0]+e,np.abs(y-c[1])-h[1]+e,np.abs(z-c[2])-h[2]+e
    return np.minimum(np.maximum(X,np.maximum(Y,Z)),0)+np.sqrt(np.maximum(X,0)**2+np.maximum(Y,0)**2+np.maximum(Z,0)**2)-e
G_=lambda z,c,w:np.exp(-((z-c)/w)**2)
def bone(x,y,z):
    # верхний и нижний концы чуть повёрнуты друг к другу
    f=-.26*np.clip(x/15,-1,1);c,s=np.cos(f),np.sin(f);y,z=y*c-z*s,y*s+z*c;x=x-.07*z
    cut=lambda d,w,e:smax(d,np.abs(z)-w,e)
    # верхний блок: плавное седло между двумя гребнями, наружный гребень выше
    r=6.7+2.5*G_(z,6.9,2.7)+1.8*G_(z,-6.6,2.9);a=cut((np.hypot(x+5.9,y-.3)-r)*.86,9.5,1.9)
    # нижняя головка: два мыщелка с неглубокой ложбинкой
    r=5.5+1.35*G_(z,5.4,3.2)+.95*G_(z,-5.6,3.1);p=cut((np.hypot(x-8.7,y+.8)-r)*.9,9.2,2.1)
    # тело; сзади гладкая выпуклая площадка, спереди впадина
    t=rbox(x,y,z,(1.4,-2.6,0),(8.8,5.0,8.0),3.0);e=ell(x,y,z,(.6,-4.5,.2),(11.2,4.3,7.9))
    d=smin(t,e,1.4);d=smin(d,a,1.5);d=smin(d,p,1.6)
    # боковые щёки: наружная — косая «почка» с чашкой (алшы), внутренняя ровнее (тәйке)
    q=.36;u,v=(x+1.6)*np.cos(q)+(y+.9)*np.sin(q),-(x+1.6)*np.sin(q)+(y+.9)*np.cos(q);d=smin(d,ell(u,v,z,(0,0,7.5),(10.4,6.6,2.5)),1.0)
    q=-.14;u,v=(x+.6)*np.cos(q)+(y+.7)*np.sin(q),-(x+.6)*np.sin(q)+(y+.7)*np.cos(q);d=smin(d,ell(u,v,z,(0,0,-7.3),(10.8,6.3,2.4)),1.0)
    d=smax(d,-ell(x,y,z,(2.9,7.4,-.3),(4.3,6.4,6.4)),1.3)
    d=smax(d,-ell(x,y,z,(-3.4,-.6,13.0),(7.6,4.8,4.4)),.7);d=smax(d,-ell(x,y,z,(-2.2,-.2,-12.9),(8.2,4.9,3.9)),.9)
    d=smax(d,-ell(x,y,z,(4.4,5.4,10.2),(2.7,5.2,4.2)),.9);d=smax(d,-ell(x,y,z,(4.0,5.8,-10.0),(2.6,5.0,3.8)),1.0)
    d=smax(d,-ell(x,y,z,(6.0,-8.2,10.6),(3.2,3.6,4.4)),1.0)
    return smin(d,ell(x,y,z,(1.2,-5.7,7.9),(3.0,2.2,1.9)),.9)
H=.36;ax=[np.arange(-18,18+H,H),np.arange(-12.5,12.5+H,H),np.arange(-13,13+H,H)]
X,Y,Z=np.meshgrid(*ax,indexing='ij');D=bone(X,Y,Z)
V,F,_,_=marching_cubes(D,0,spacing=(H,H,H));V+=np.array([a[0] for a in ax])
def grad(P,e=.12):
    G=np.stack([bone(*(P+np.eye(3)[i]*e).T)-bone(*(P-np.eye(3)[i]*e).T) for i in range(3)],1);return G/np.linalg.norm(G,axis=1,keepdims=True)
N_=int(sys.argv[1]) if len(sys.argv)>1 else 620
m=pyfqmr.Simplify();m.setMesh(V,F);m.simplify_mesh(target_count=N_,aggressiveness=8,preserve_border=False,verbose=0,lossless=False);P,T,_=m.getMesh();P=np.array(P);T=np.array(T)
if (np.einsum('ij,ij->i',np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),grad(P[T].mean(1)))<0).mean()>.5:T=T[:,[0,2,1]]
G=grad(P)
# тень в углублениях: сколько неба видно из точки; и выпуклость — рёбра вытерты добела
rng=np.random.default_rng(3);R=rng.normal(size=(220,3));R/=np.linalg.norm(R,axis=1,keepdims=True)
ao=np.zeros(len(P))
for r in R:
    c=G@r;w=c>.05;hit=np.zeros(len(P),bool)
    for s in (.7,1.3,2.2,3.4,5,7,9.5):hit|=bone(*(P+G*.25+r*s).T)<0
    ao+=np.where(w,c*(~hit),0)
ao/=np.maximum(1e-6,np.array([(G@r)*((G@r)>.05) for r in R]).sum(0));hol=np.clip(-(bone(*(P+G*2.6).T)-2.6)/1.0,0,1);rib=np.clip((bone(*(P-G*2.6).T)+2.6)/1.1,0,1)
c0=np.array([226,206,164.]);c1=np.array([186,134,68.]);c2=np.array([242,232,206.])
k=np.clip(hol*.85+np.clip((.97-ao)/.35,0,1)*.9,0,1)[:,None];C=c0*(1-k)+c1*k;w=(rib*(1-k[:,0]))[:,None];C=C*(1-w*.8)+c2*w*.8
# потемневшие от рук и жира торцы, как на старых косточках
z=.5+.5*np.sin(P[:,0]*.9+1.3)*np.sin(P[:,1]*.8)*np.sin(P[:,2]*.7+.6);q=np.clip((np.abs(P[:,0])-10.5)/4,0,1)*z;C=C*(1-.38*q[:,None])
C*=(.55+.45*ao)[:,None]
c=(P.max(0)+P.min(0))/2;P=(P-c)/30.;print('размер',(P.max(0)-P.min(0)).round(3),'вершин',len(P),'граней',len(T),'тень',ao.min().round(2),ao.mean().round(2))
# на какой стороне сколько от середины до земли: лежит бүк (−y вверх), шік (+y вверх), алшы (+z вверх), тәйке (−z вверх)
print('от середины до земли: шік',-P[:,1].min().round(3),'бүк',P[:,1].max().round(3),'алшы',-P[:,2].min().round(3),'тәйке',P[:,2].max().round(3))
import base64
b=lambda a,t:base64.b64encode(np.asarray(a).astype(t).tobytes()).decode()
o=dict(P=b(np.round(P*30000),'<i2'),N=b(np.round(G*127),'i1'),C=b(np.clip(C,0,255).round(),'u1'),I=b(T,'<u2'),h=[float((-P[:,1].min()).round(3)),float(P[:,1].max().round(3)),float((-P[:,2].min()).round(3)),float(P[:,2].max().round(3))])
open('/home/claude/oiyn/src/3e_asyq_.js','w',encoding='utf8').write('// форма асық: py/asyq.py\nconst ASYQ_='+json.dumps(o,separators=(',',':'))+';\n')
print('КБ',len(json.dumps(o))/1024);np.savez('/tmp/asq/a.npz',P=P,T=T,G=G,C=C)
