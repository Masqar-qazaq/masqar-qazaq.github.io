# лёгкая сетка лошади для сайта: половина точно по оси, развёртка; три подробности
import sys;sys.path.insert(0,'/home/claude/janly')
from setka import *
import pyfqmr,pickle,time
def simp(V,T,n):
    s=pyfqmr.Simplify();s.setMesh(V,T);s.simplify_mesh(target_count=n,aggressiveness=3.5,preserve_border=False,verbose=0,max_iterations=300);V,T,_=s.getMesh();return clean(V,T.astype(int))
def cut0(V,T,snap=.004):
    """обрезать по плоскости x=0: край ровно на оси"""
    V=V.copy();V[np.abs(V[:,0])<snap,0]=0;P=list(V);key={};O=[]
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in key:t=V[a,0]/(V[a,0]-V[b,0]);p=V[a]+(V[b]-V[a])*t;p[0]=0;key[k]=len(P);P.append(p)
        return key[k]
    for t in T:
        s=np.sign(V[t,0]).astype(int)
        if (s<=0).all():continue
        if (s>=0).all():O.append(t);continue
        i=int(np.argmax(s*0+(s==(1 if (s>0).sum()==1 else -1))));t=np.roll(t,-i);s=np.roll(s,-i);a,b,c_=t
        if s[0]>0:O.append([a,mid(a,b) if s[1]<0 else b,mid(a,c_) if s[2]<0 else c_])
        else:
            if s[1]==0:O.append([b,c_,mid(c_,a)])
            elif s[2]==0:O.append([b,c_,mid(a,b)][:]) if False else O.append([mid(a,b),b,c_])
            else:x,y=mid(a,b),mid(c_,a);O+=[[x,b,c_],[x,c_,y]]
    return clean(np.array(P),np.array(O))
def base(h=.005):
    c=whole(detail=False);V,T=c.mesh((0,0,-.86),(.40,1.95,1.55),h);V=relax(c,V,T,2);T=T[(V[T][:,:,0]>-.05).all(1)];return c,*clean(V,T)
# голова и копыта важнее: перед упрощением растягиваем их, потом возвращаем
def warp(V,k=1.9,inv=False):
    P=V.copy();C=H(.26,-.09);
    def g(P):
        d=np.linalg.norm((P-C)*[1.,1,1],axis=1);return d
    if not inv:
        d=g(P);R=.42;s=np.where(d<R,1+(k-1)*(1-np.clip(d/R,0,1)**2),1);return C+(P-C)*s[:,None]
    d2=g(P);R=.42;d=np.minimum(d2,R)
    for _ in range(40):
        s=1+(k-1)*(1-np.clip(d/R,0,1)**2);d=np.where(d2<R*1.0001,d-.5*(d*s-d2),d2)
        d=np.clip(d,0,None)
    s=np.where(d2>1e-9,d/np.maximum(d2,1e-9),1);return C+(P-C)*np.where(d2<R*1.0001,s,1)[:,None]
def low(V,T,n,k):
    # растяжение должно быть однозначным: проверяем обратным ходом
    W=warp(V,k);v,t=simp(W,T,n);v=warp(v,k,True);return cut0(v,t)
if __name__=='__main__':
    from vid import *
    t=time.time();c,V,T=base();print('половина с запасом',len(T),round(time.time()-t,1));pickle.dump((V,T),open('half.pkl','wb'));I=[];L=[]
    r=warp(warp(V,1.45),1.45,True);print('обратный ход, мм',np.abs(r-V).max()*1000)
    for n in(6200,1700,420):
        v,q=low(V,T,n,1.45);b=(v[:,0]<1e-9).sum();print(n,'→',len(q),'точек',len(v),'на оси',b);L.append((v,q))
        W=np.vstack([v,v*[-1,1,1]]);Q=np.vstack([q,q[:,::-1]+len(v)]);I+=[view(W,Q,(2.6,1.35,3.4),(0,.98,.12),30,900,700),view(W,Q,(1.35,1.75,2.15),(0,1.62,1.2),24,900,700)]
    pickle.dump(L,open('low.pkl','wb'));cv2.imwrite('niz.jpg',sheet(I,2),[1,80])
