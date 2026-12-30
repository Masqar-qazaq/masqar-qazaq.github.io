# быстрый просмотр сетки без Blender: глина, мягкий свет, 1-2 секунды на вид
import numpy as np,cv2
from numba import njit,prange
@njit(cache=True,fastmath=True)
def rast(X,Y,Z,T,w,h,zb,ib,bu,bv):
    for t in range(len(T)):
        a,b,c=T[t];x0,y0,x1,y1,x2,y2=X[a],Y[a],X[b],Y[b],X[c],Y[c]
        if Z[a]<=.01 or Z[b]<=.01 or Z[c]<=.01:continue
        ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(ar)<1e-9:continue
        ia=max(0,int(np.floor(min(x0,x1,x2))));ib_=min(w-1,int(np.ceil(max(x0,x1,x2))));ja=max(0,int(np.floor(min(y0,y1,y2))));jb=min(h-1,int(np.ceil(max(y0,y1,y2))))
        for j in range(ja,jb+1):
            for i in range(ia,ib_+1):
                px=i+.5;py=j+.5;u=((x1-px)*(y2-py)-(x2-px)*(y1-py))/ar;v=((x2-px)*(y0-py)-(x0-px)*(y2-py))/ar;q=1-u-v
                if u<-1e-4 or v<-1e-4 or q<-1e-4:continue
                z=1/(u/Z[a]+v/Z[b]+q/Z[c])
                if z<zb[j,i]:zb[j,i]=z;ib[j,i]=t;bu[j,i]=u*z/Z[a];bv[j,i]=v*z/Z[b]
def normals(V,T):
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]];f=np.cross(b-a,c-a);N=np.zeros_like(V)
    for k in range(3):
        for d in range(3):N[:,d]+=np.bincount(T[:,k],f[:,d],len(V))
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
def look(e,t,up=(0,1,0)):
    e,t=np.array(e,float),np.array(t,float);f=t-e;f/=np.linalg.norm(f);r=np.cross(f,up);r/=np.linalg.norm(r);u=np.cross(r,f);return e,r,u,f
def view(V,T,e,t,fov=30,w=760,h=560,col=None,N=None,grid=None,bg=(.60,.64,.70)):
    ss=2;W,H=w*ss,h*ss;e,r,u,f=look(e,t);P=V-e;x,y,z=P@r,P@u,P@f;k=H/2/np.tan(np.radians(fov)/2);X=W/2+x/z*k;Y=H/2-y/z*k
    zb=np.full((H,W),1e9);ib=np.full((H,W),-1,np.int64);bu=np.zeros((H,W));bv=np.zeros((H,W));rast(X,Y,z,T.astype(np.int64),W,H,zb,ib,bu,bv)
    if N is None:N=normals(V,T)
    m=ib>=0;tt=T[ib[m]];a,b=bu[m][:,None],bv[m][:,None];n=N[tt[:,0]]*a+N[tt[:,1]]*b+N[tt[:,2]]*(1-a-b);n/=np.linalg.norm(n,axis=1)[:,None]
    c=np.array([.62,.48,.38]) if col is None else col[tt[:,0]]*a+col[tt[:,1]]*b+col[tt[:,2]]*(1-a-b)
    L=[(r*.55+u*.62-f*.45,1.15,(1,.95,.88)),(-r*.8+u*.15-f*.35,.32,(.75,.85,1)),(u,.22,(.8,.9,1)),(-u,.10,(1,.9,.7))];S=np.full((len(n),3),.10)
    for d,q,cc in L:d=d/np.linalg.norm(d);S+=np.maximum(n@d,0)[:,None]*q*np.array(cc)
    d=L[0][0]/np.linalg.norm(L[0][0])-f;d/=np.linalg.norm(d);sp=np.maximum(n@d,0)**28*.16
    I=np.ones((H,W,3))*np.array(bg);I[m]=np.clip(c*S+sp[:,None],0,1.5);I=cv2.resize(I,(w,h),interpolation=cv2.INTER_AREA);I=np.clip(I,0,1)**(1/2.0);return(I[:,:,::-1]*255).astype(np.uint8)
def ortho(V,T,ax,c,span,w=900,h=700,step=.1,**q):
    """вид без перспективы с сеткой: ax 'x' сбоку, 'z' спереди, 'y' сверху"""
    D=60.;d=dict(x=(1,0,0),z=(0,0,1),y=(0,1,0))[ax];up=(0,1,0) if ax!='y' else (0,0,1);e=np.array(c)+np.array(d)*D;fov=2*np.degrees(np.arctan(span/2/D));a=np.array(e,float)
    e0,r,u,f=look(e,c,up);k=h/2/np.tan(np.radians(fov)/2)
    I=_view_up(V,T,e,c,fov,w,h,up,q)
    for i in range(-40,41):
        g=round(i*step,3)
        for v,horiz in((r,False),(u,True)):
            axis=int(np.argmax(np.abs(v)));s=np.sign(v[axis]);p=(g-np.array(c)[axis])*s;pos=(w/2+p/D*k) if not horiz else (h/2-p/D*k)
            if 0<=pos<(w if not horiz else h):
                pos=int(pos);cc=(90,90,90) if abs(g*2-round(g*2))>1e-6 else (30,30,160)
                if horiz:cv2.line(I,(0,pos),(w,pos),cc,1);cv2.putText(I,f'{"xyz"[axis]}{g:g}',(2,pos-2),0,.34,(0,0,0),1)
                else:cv2.line(I,(pos,0),(pos,h),cc,1);cv2.putText(I,f'{"xyz"[axis]}{g:g}',(pos+2,10),0,.34,(0,0,0),1)
    return I
def _view_up(V,T,e,t,fov,w,h,up,q):
    global look;old=look
    try:
        look=lambda a,b,u_=(0,1,0):old(a,b,up);return view(V,T,e,t,fov,w,h,**q)
    finally:look=old
def sheet(L,cols=2):
    h=max(i.shape[0] for i in L);w=max(i.shape[1] for i in L);r=-(-len(L)//cols);S=np.zeros((r*h,cols*w,3),np.uint8)
    for k,i in enumerate(L):S[(k//cols)*h:(k//cols)*h+i.shape[0],(k%cols)*w:(k%cols)*w+i.shape[1]]=i
    return S
