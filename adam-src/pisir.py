# выпечка одежды: с подробной ткани на лёгкую сетку — складки, тени, отделка, узор
import sys;sys.path.insert(0,'/home/claude/adam')
import numpy as np,cv2,xatlas,pyfqmr,time
from numba import njit
from scipy import ndimage as nd
from luch import *
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def thin(V,F,tris_,border=True,agg=5):
    T=tris(F);m=pyfqmr.Simplify();m.setMesh(V.astype(np.float64),T.astype(np.int32));m.simplify_mesh(target_count=int(tris_),aggressiveness=agg,preserve_border=False if not border else False,verbose=False);v,f,_=m.getMesh();return np.array(v),np.array(f).astype(np.int64)
def thin_border(V,F,tris_,keep=1.,wall=.05,eps=.006):
    # край полотна держим: вдоль него пришиваем «стенку», и упрощение не съедает подол
    T=tris(F);E={}
    for t in T:
        for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):E.setdefault((min(a,b),max(a,b)),[]).append((a,b))
    B=[v[0] for v in E.values() if len(v)==1];N=vnormals(V,T);bi=np.unique(np.array(B).ravel()) if B else np.zeros(0,int);r={i:len(V)+k for k,i in enumerate(bi)};W=V[bi]-N[bi]*wall if len(bi) else np.zeros((0,3));Q=[]
    for a,b in B:Q+=[(b,a,r[a]),(b,r[a],r[b])]
    V2=np.vstack([V,W]);T2=np.vstack([T,np.array(Q,np.int64).reshape(-1,3)]);n=len(Q);k=tris_;res=None
    for _ in range(6):
        v,f=thin(V2,T2,k+max(0,n)*0+k*.15)
        # стенку отрезаем: её точки далеко от полотна
        t=Tree(V,T);d,_,_,_=t.near(v);ok=d[f].max(1)<eps;g=f[ok];res=(v,g)
        if len(g)>tris_*1.04:k*=tris_/len(g)
        elif len(g)<tris_*.93:k*=tris_/max(1,len(g))
        else:break
    v,g=res;u,i=np.unique(g,return_inverse=True);return v[u],i.reshape(-1,3)
def unwrap(parts,S,pad=5,cost=6.,grow=None):
    """развёртка всех кусков на один лист; parts — [(V,T,во сколько раз крупнее)]"""
    def go(tu):
        a=xatlas.Atlas()
        for V,T,k in parts:a.add_mesh((V*k).astype(np.float32),T.astype(np.uint32))
        co=xatlas.ChartOptions();co.max_cost=cost;co.normal_deviation_weight=.7;co.roundness_weight=.02;co.straightness_weight=1.5;co.normal_seam_weight=.5;co.max_iterations=2;po=xatlas.PackOptions();po.resolution=0;po.texels_per_unit=tu;po.padding=pad;po.bilinear=True;po.create_image=False;po.rotate_charts_to_axis=True;po.bruteForce=S<=1024;a.generate(co,po);return a
    A3=sum(np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1).sum()/2*k*k for V,T,k in parts);tu=S*np.sqrt(.66/A3);best=None
    for _ in range(12):
        a=go(tu);m=max(a.width,a.height)
        if m<=S and (best is None or tu>best[0]):best=(tu,a)
        tu*=(.985*S/m) if m>S else 1.025
        if best and m>S and tu<best[0]*1.008:break
    tu,a=best;print('  развёртка: кусков',a.chart_count,'точка, мм',round(1000/tu,2),'лист',a.width,a.height);out=[]
    for i in range(len(parts)):vm,I,uv=a[i];out.append((vm.astype(int),I.astype(int),uv*[a.width/S,a.height/S]))
    return out,1/tu
@njit(cache=True)
def uvrast(U,T,S,tid,ba,bb,base):
    for t in range(len(T)):
        a,b,c=T[t];x0,y0,x1,y1,x2,y2=U[a,0]*S,U[a,1]*S,U[b,0]*S,U[b,1]*S,U[c,0]*S,U[c,1]*S;ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(ar)<1e-12:continue
        for j in range(max(0,int(min(y0,y1,y2))-1),min(S-1,int(max(y0,y1,y2))+1)+1):
            for i in range(max(0,int(min(x0,x1,x2))-1),min(S-1,int(max(x0,x1,x2))+1)+1):
                px=i+.5;py=j+.5;u=((x1-px)*(y2-py)-(x2-px)*(y1-py))/ar;v=((x2-px)*(y0-py)-(x0-px)*(y2-py))/ar;w=1-u-v
                if min(u,v,w)>-1e-6:tid[j,i]=t+base;ba[j,i]=u;bb[j,i]=v
def spread(im,m):
    i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True);return im[i[0],i[1]]
def weld(V,T):
    """нормали как их посчитает страница: совпавшие точки складываются"""
    f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);K=np.round(V*4000).astype(np.int64);_,g=np.unique(K,axis=0,return_inverse=True);g=g.ravel();N=np.zeros((g.max()+1,3))
    for k in range(3):
        for d in range(3):N[:,d]+=np.bincount(g[T[:,k]],f[:,d],len(N))
    N/=np.maximum(np.linalg.norm(N,axis=1),1e-14)[:,None];return N[g]
def bake(P,S,occ,rays=40,fine=None,reach=.55,uvs=None,pad=5):
    """P — куски: dict(V,T лёгкая; hV,hT подробная; mat; k — во сколько раз крупнее; at — {имя: по точкам подробной}); occ — деревья, что заслоняют небо
    fine(куски, X, n, A) -> (высота в метрах, {план: значения}) по точкам листа"""
    t0=time.time();uv_,px=uvs or unwrap([(p.get('flat',p['V']),p['T'],p.get('k',1.)) for p in P],S,pad);tid=np.full((S,S),-1,np.int64);ba=np.zeros((S,S));bb=np.zeros((S,S));VV=[];TT=[];UU=[];NN=[];MM=[];PI=[];o=0;tb=0
    for i,(p,(vm,I,uv)) in enumerate(zip(P,uv_)):
        N=weld(p['V'],p['T']);VV.append(p['V'][vm]);NN.append(N[vm]);UU.append(uv);TT.append(I+o);PI.append(np.full(len(vm),i));uvrast(uv.astype(float),I,S,tid,ba,bb,tb);o+=len(vm);tb+=len(I)
    V=np.vstack(VV);T=np.vstack(TT);U=np.vstack(UU);N=np.vstack(NN);pi=np.concatenate(PI);m=tid>=0;tt=T[tid[m]];a,b=ba[m][:,None],bb[m][:,None];c=1-a-b;X0=V[tt[:,0]]*a+V[tt[:,1]]*b+V[tt[:,2]]*c;n=N[tt[:,0]]*a+N[tt[:,1]]*b+N[tt[:,2]]*c;n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None];wh=pi[tt[:,0]]
    X=X0.copy();G=n.copy();A={}
    for i,p in enumerate(P):
        q=np.nonzero(wh==i)[0]
        if not len(q):continue
        t=p.get('tree') or Tree(p['hV'],p['hT']);hN=p.get('hN');hN=vnormals(t.V,t.T) if hN is None else hN;d,j,u,v=t.near(X0[q]);X[q]=t.at(j,u,v);g=t.at(j,u,v,hN);g/=np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None];sg=np.sign((g*n[q]).sum(1));bad=(g*n[q]).sum(1)<.1;g[bad]=n[q][bad];G[q]=g
        for k,x in p.get('at',{}).items():
            y=t.at(j,u,v,np.asarray(x,float));A.setdefault(k,np.zeros((len(X),)+y.shape[1:]))[q]=y
    print('  перенос',round(time.time()-t0,1),flush=True)
    # затенение считаем через точку и сглаживаем
    sel=np.zeros((S,S),bool);sel[::2,::2]=1;s2=sel[m];o_=np.ones((S,S));idx=np.nonzero(m);o2=ao(X[s2],G[s2],occ,rays,reach);im=np.zeros((S//2,S//2));w=np.zeros((S//2,S//2));jj,ii=idx[0][s2]//2,idx[1][s2]//2;im[jj,ii]=o2;w[jj,ii]=1
    full=spread(im,w>0);full=cv2.GaussianBlur(full,(0,0),.7);O=cv2.resize(full,(S,S),interpolation=cv2.INTER_LINEAR)[m];print('  тени',round(time.time()-t0,1),flush=True)
    # рамка развёртки: как её восстановит шейдер из производных
    p0,p1,p2=V[T[:,0]],V[T[:,1]],V[T[:,2]];u0,u1,u2=U[T[:,0]],U[T[:,1]],U[T[:,2]];e1,e2=p1-p0,p2-p0;du1,du2=u1-u0,u2-u0;fn=np.cross(e1,e2);A2=np.maximum((fn**2).sum(1),1e-18);r1=np.cross(e2,fn)/A2[:,None];r2=np.cross(fn,e1)/A2[:,None];GU=r1*du1[:,:1]+r2*du2[:,:1];GV=r1*du1[:,1:]+r2*du2[:,1:];ti=tid[m]
    Tn=GU[ti];Bn=GV[ti];Tn=Tn-(Tn*n).sum(1)[:,None]*n;Bn=Bn-(Bn*n).sum(1)[:,None]*n;L_=np.sqrt(np.maximum((Tn**2).sum(1),(Bn**2).sum(1)))[:,None]+1e-12;Tn/=L_;Bn/=L_;M=np.stack([Tn,Bn,n],2)
    det=np.linalg.det(M);good=np.abs(det)>1e-4;co=np.tile([0,0,1.],(len(X),1));co[good]=np.linalg.solve(M[good],G[good][:,:,None])[:,:,0];co/=np.maximum(np.linalg.norm(co,axis=1),1e-9)[:,None];pl={}
    if fine:
        h,ex=fine(P,X,G,A,wh,O);H=np.zeros((S,S));H[m]=h;H=spread(H,m);ed=cv2.erode(m.astype(np.uint8),np.ones((3,3)))>0;gx=np.where(ed,(np.roll(H,-1,1)-np.roll(H,1,1))/(2*px),0)[m];gy=np.where(ed,(np.roll(H,-1,0)-np.roll(H,1,0))/(2*px),0)[m];kk=np.array([p.get('k',1.) for p in P])[wh];co[:,0]-=gx*kk;co[:,1]-=gy*kk;co/=np.linalg.norm(co,axis=1)[:,None]
    else:ex={}
    def put(k,v,bg):im=np.full((S,S),float(bg));im[m]=v;pl[k]=spread(im,m)
    put('nx',np.clip(co[:,0]*.5+.5,0,1),.5);put('ny',np.clip(co[:,1]*.5+.5,0,1),.5);put('ao',O*ex.pop('_ao',1.),1)
    for k,v in ex.items():put(k,np.clip(v,0,1),0)
    print('  готово',round(time.time()-t0,1),flush=True);return dict(V=V,T=T,U=U,N=N,piece=pi,planes=pl,mask=m,px=px,S=S)
