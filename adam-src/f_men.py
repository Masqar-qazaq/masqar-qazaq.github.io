# мужчины и мальчик: халат, рубаха в вороте, пояс, штаны, сапоги
from kur import *
def men(name,cloth,sk='m',tri=(4300,1250),S=1024,quilt=0.,width=.036,belt='kumis',hemtop=.42,chest=.255,vw=.112,extra=None,bt=(480,150),scale=.088,cloth_=None,sit=False):
    d=pickle.load(open(f'/home/claude/adam/tk_{cloth}.pkl','rb'));V=d['V'];m=d['m'];T=tris([tuple(f) for f in d['F']]);piv=SK_['B'][sk]['piv'];k=piv[ID['calf_l']][1]/.49;rob=Tree(V,T);hN=vnormals(V,T);eg=m['at']['edge'][:,None];wy=m['wy'];cz=float(piv[ID['spine1']][2]);ny=float(np.ravel(m['ny'])[-2] if np.size(m['ny'])==3 else m['ny']);vd=m['vneck'][1]/k
    def cov(q):
        for _ in range(2):
            d_,i_,u_,v_=rob.near(q);b_=rob.at(i_,u_,v_);g_=rob.at(i_,u_,v_,hN);g_/=np.maximum(np.linalg.norm(g_,axis=1),1e-9)[:,None];e_=rob.at(i_,u_,v_,eg)[:,0];mg=.005*k+.50*np.clip(e_,0,.040*k);s_=((q-b_)*g_).sum(1);on=(d_<.045*k)&(s_>-mg);q=q.copy();q[on]-=g_[on]*(s_+mg)[on][:,None]
        return q
    sh=patch(sk,lambda p:(abs(p[0])<vw*k and p[1]>ny-(vd+.085)*k and p[1]<ny+.030*k and (p[2]>piv[ID['neck']][2]-.02*k or p[1]>ny-.050*k)),out=.0065*k);nn=piv[ID['head']]-piv[ID['neck']];nn[0]=0;nn/=np.linalg.norm(nn);sh=slice_(sh[0],sh[1],piv[ID['neck']]+nn*.0085*k,nn);sh=(cov(sh[0]),sh[1]);sv,st=refine(*sh,2);sv=cov(sv)
    def frobe(X,G,A):return trims(A,X,G,width*k,quilt=quilt,scale=scale*k)
    P=[dict(n='robe',hV=V,hT=T,lo=light(V,T,*tri),k=1.,mat=0,at=m['at'],V0=d['V0'],w='skirt',fine=frobe)]
    ba=np.maximum(m['at']['arm'],np.abs(np.asarray(d['V0'])[:,1]-wy)>.035*k) if sit else m['at']['arm']
    if belt=='kumis':P.append(silver(V,T,wy,k,h=.050,th=.006,pitch=.052,arm=ba))
    elif belt=='belbeu':P.append(sash(V,T,wy,k,ba))
    P.append(dict(n='shirt',hV=sv,hT=st,lo=[thin_border(cov(sh[0]),sh[1],n) for n in(190,60)],k=.8,mat=2,w='skin',fine=lambda X,G,A:((noise3(X*np.array([1,.35,1]),46/k,3)-.5)*.0030*k+(noise3(X,150/k,4)-.5)*.0006*k,np.zeros(len(X)),np.ones(len(X)))));P.append(collar_(sk))
    P+=boots(sk,bt=bt,top=hemtop,rob=rob,hN=hN)
    if extra:extra(P,dict(V=V,T=T,k=k,wy=wy,m=m,rob=rob,hN=hN,piv=piv,sk=sk,d=d))
    return figure(name,sk,P,wy,m['hem'],cz,S,cloth=cloth)
def sash(V,T,wy,k,arm,h=.085,seed=2):
    """белбеу: широкий матерчатый кушак в складках, концы свисают сбоку"""
    hi,lo,inf=band(V,T,wy,h=h*k,th=.010*k,arm=arm);l1=band(V,T,wy,h=h*k,th=.010*k,seg=14,arm=arm)[1];c=inf['c']
    # узел и два конца слева спереди
    a0=.55;r=np.interp(a0,inf['A'],inf['R'],period=2*np.pi);d=np.array([np.sin(a0),0,np.cos(a0)]);s=np.array([np.cos(a0),0,-np.sin(a0)]);p=np.array([0,wy,c[1]])+d*(r+.012*k);C=Clay();C.ell(p+np.array([0,.004,0])*k,np.array([.026,.030,.017])*k,np.stack([s,[0,1.,0],d]),k=.004*k)
    for g,l in((-1,.20),(1,.26)):Q=[p+s*(g*.006*k),p+s*(g*.020*k)+np.array([0,-.05*k,0])+d*.004*k,p+s*(g*.028*k)+np.array([0,-l*.6*k,0])+d*.002*k,p+s*(g*.034*k)+np.array([0,-l*k,0])];C.tube(Q,np.array([.012,.017,.022,.027])*k,np.array([.009,.007,.006,.005])*k,side=s,k=.008*k,cap=.2)
    lo_=np.minimum(p-.10*k,p+np.array([0,-.30*k,0])-.02*k);hi_=p+.10*k;kv,kt=C.mesh(lo_,hi_,.0036*k,mirror=False);HV=np.vstack([hi[0],kv]);HT=np.vstack([hi[1],kt+len(hi[0])]);j=lambda b,n:(lambda q:(np.vstack([b[0],q[0]]),np.vstack([b[1],q[1]+len(b[0])])))(thin(kv,kt,n))
    def fine(X,G,A):
        a=np.arctan2(X[:,0],X[:,2]-c[1]);y=(X[:,1]-wy)/k;h_=(noise3(np.c_[a*1.3,y*70,0*y],1.5,3)-.5)*.0060+(noise3(np.c_[a*2.6,y*170,0*y],1.4,7)-.5)*.0026;dn=y<-.045;h_=np.where(dn,(noise3(np.c_[(X@s)/k*150,y*5,0*y],1.,4)-.5)*.0040,h_);return h_*k,np.zeros(len(X)),np.ones(len(X))
    return dict(n='belt',hV=HV,hT=HT,lo=[j(lo,260),j(l1,70)],k=.9,mat=7,w='belt',fine=fine)
if __name__=='__main__':
    for n in sys.argv[1:]:
        if n=='qart':men('qart','qart',quilt=.0011,belt='belbeu',chest=.30,vw=.118)
        elif n=='bala':men('bala','bala','k',tri=(3000,850),S=1024,belt='belbeu',hemtop=.46,width=.030,scale=.078,bt=(380,120))
