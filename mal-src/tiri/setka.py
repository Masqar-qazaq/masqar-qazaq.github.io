# подробная сетка: тело шагом 5 мм, голова 2 мм, у глаза, ноздри и губ до 0.7 мм; нормали — от самой формы
import sys;sys.path.insert(0,'/home/claude/janly')
from at import *
def refine(c,V,T,L,it=4):
    """делим рёбра длиннее L(p), новые точки кладём на поверхность"""
    for _ in range(it):
        E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);U,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();m=(V[U[:,0]]+V[U[:,1]])/2;l=np.linalg.norm(V[U[:,0]]-V[U[:,1]],axis=1);cut=l>1.35*L(m)
        if not cut.any():break
        nid=np.full(len(U),-1);nid[cut]=len(V)+np.arange(cut.sum());P=m[cut]
        for _ in range(3):g=c.grad(P,1.5e-4);P=P-(c.f(P)/np.maximum((g**2).sum(1),.25))[:,None]*g
        V=np.vstack([V,P]);n=len(T);e=nid[np.c_[inv[:n],inv[n:2*n],inv[2*n:]]];k=(e>=0).sum(1);O=[T[k==0]]
        t,x=T[k==3],e[k==3];O+=[np.c_[t[:,0],x[:,0],x[:,2]],np.c_[x[:,0],t[:,1],x[:,1]],np.c_[x[:,2],x[:,1],t[:,2]],x]
        for r in range(3):
            q=(k==1)&(e[:,r]>=0);t=np.roll(T[q],-r,1);x=e[q][:,r];O+=[np.c_[t[:,0],x,t[:,2]],np.c_[x,t[:,1],t[:,2]]]
            q=(k==2)&(e[:,r]<0);t=np.roll(T[q],-r,1);y=np.roll(e[q],-r,1);a,b,d=t.T;y1,y2=y[:,1],y[:,2];O+=[np.c_[a,b,y1],np.c_[a,y1,y2],np.c_[y2,y1,d]]
        T=np.vstack(O)
    return V,T
def relax(c,V,T,n=2,lam=.4,fix=None):
    """выравниваем треугольники по поверхности"""
    I=np.r_[T[:,0],T[:,1],T[:,2],T[:,1],T[:,2],T[:,0]];J=np.r_[T[:,1],T[:,2],T[:,0],T[:,0],T[:,1],T[:,2]];E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1);U,cn=np.unique(E,axis=0,return_counts=True);bd=np.zeros(len(V),bool);bd[U[cn==1].ravel()]=1
    for _ in range(n):
        S=np.stack([np.bincount(I,V[J,d],len(V)) for d in range(3)],1)/np.maximum(np.bincount(I,minlength=len(V)),1)[:,None];D_=S-V;g=c.grad(V,1.5e-4);nn=g/np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None];D_-=(D_*nn).sum(1)[:,None]*nn;D_[bd]=0;V=V+lam*D_
        for _ in range(2):g=c.grad(V,1.5e-4);V=V-(np.where(bd,0,c.f(V))/np.maximum((g**2).sum(1),.25))[:,None]*g
    return V
EL=EYE+np.array([.022,0,0]);NO=H(.500,-.062,.055)
def size(m):
    p=np.c_[np.abs(m[:,0]),m[:,1:]];d=np.linalg.norm(p-EL,axis=1);n=np.linalg.norm(p-NO,axis=1);s=(p-O)@D;h=(p-O)@N;r=np.full(len(m),.0021)
    r=np.minimum(r,np.interp(d,[.030,.045],[.0007,.0021]));r=np.minimum(r,np.interp(n,[.030,.05],[.0011,.0021]));mo=np.abs(h+.109)/.012;r=np.where((s>.45)&(mo<1),np.minimum(r,.0011),r);return r
def horse():
    c=whole();A_=c.mesh((0,0,-.86),(.40,1.95,1.55),.005);BL=np.array([0,1.33,1.045]);
    V,T=A_;V=relax(c,V,T,2)
    inside=lambda p:(p[:,2]>1.075)&(p[:,1]>1.30)
    T=T[~inside(V[T].mean(1))];V,T=clean(V,T)
    W,U=c.mesh((0,1.28,1.06),(.17,1.96,1.56),.0021);W=relax(c,W,U,2);W,U=refine(c,W,U,size,4);W=relax(c,W,U,1,.3)
    nr=lambda P:(lambda g:g/np.linalg.norm(g,axis=1)[:,None])(c.grad(P,1.3e-3))
    return c,dict(V=V,T=T,N=nr(V)),dict(V=W,T=U,N=nr(W))
if __name__=='__main__':
    import time,pickle;from vid import *
    t=time.time();c,b,h=horse();print('тело',len(b['T']),'голова',len(h['T']),round(time.time()-t,1));pickle.dump(dict(b=b,h=h),open('at2.pkl','wb'))
    V=np.vstack([b['V'],h['V']]);T=np.vstack([b['T'],h['T']+len(b['V'])]);n=np.vstack([b['N'],h['N']]);C=H(.27,-.09)
    S=sheet([view(V,T,C+np.array([2.,0,0]),C,19,1000,800,N=n),view(V,T,C+np.array([1.3,.25,1.5]),C,19,1000,800,N=n),view(V,T,EYE+np.array([.8,.05,.12]),EYE,9,1000,800,N=n),view(V,T,H(.5,-.08)+np.array([.7,.0,.55]),H(.5,-.08,.02),14,1000,800,N=n)],2);cv2.imwrite('at1.jpg',S,[1,86]);print(round(time.time()-t,1))
