# женщина: длинное платье с оборками, камзол, серебряный пояс; ayel — в кимешеке с тюрбаном, boyjet — без убора (волосы и шапка отдельно)
from kur import *
def women(name,cloth='koilek',sk='f',hood=True,S=1024,tri=((2600,760),(1500,420),(1700,480)),vkw={},kz=.27,ruff=(.33,.17),sit=False):
    d=pickle.load(open(f'/home/claude/adam/tk_{cloth}.pkl','rb'));V=d['V'];T=tris([tuple(f) for f in d['F']]);m=d['m'];piv=SK_['B'][sk]['piv'];k=piv[ID['calf_l']][1]/.49;wy=m['wy'];cz=float(piv[ID['spine1']][2]);ar=m['at']['arm'];r=vest(d,sk,k,wy-kz*k,cut=sit,**vkw);kt=Tree(r['V'],r['T']);kn=vnormals(r['V'],r['T'])
    # платье прячем под камзол, рукав не трогаем
    x0=np.asarray(d['V0']);sl=np.full(len(V),-1.)
    for (c,u),g in zip(armplanes(sk),(1,-1)):sl=np.where(x0[:,0]*g>0,np.minimum((x0-c)@u+.004*k,.118*k-np.linalg.norm(np.cross(x0-c,u),axis=1)),sl)
    if sit:sl=np.where(np.ravel(np.asarray(ar,float))>.5,.05*k,-1.) # у сидящей рукав отмечен ещё в выкройке
    tor=sl<0;D=V.copy();D[tor]=under(V[tor],kt,.0055*k,.05*k,kn);P=[];hv=None
    if hood:
        q=pickle.load(open('/home/claude/adam/tk_kimeshek.pkl','rb'));HV=q['V'];HT=tris([tuple(f) for f in q['F']]);HV=lap_(HV,HT,2);ht=Tree(HV,HT);hn=vnormals(HV,HT);ed,al=edgeat(HV,HT)
        HV=HV+hn*(.006*k*np.exp(-(ed/(.045*k))**2))[:,None];ht=Tree(HV,HT)
        D=under(D,ht,.020*k,.07*k,hn);r['V']=under(r['V'],ht,.015*k,.07*k,hn);kt=Tree(r['V'],r['T'])
    if 1: # подальше от края камзола платье уводим глубже: крупные грани лёгкой сетки не прорежут его
        _,i_,u_,v_=kt.near(D);e_=kt.at(i_,u_,v_,np.asarray(r['at']['edge'])[:,None])[:,0];q_=tor&(e_>.022*k);D[q_]=under(D[q_],kt,.013*k,.05*k,vnormals(r['V'],r['T']))
    if sit and not hood: # ворот платья присобран к шее
        nk=piv[ID['neck']]
        for l in border(T):
            if len(l)>30 and D[l][:,1].mean()>nk[1]-.1*k:
                from scipy.spatial import cKDTree
                d_,_=cKDTree(D[l]).query(D);w_=np.clip(1-d_/(.045*k),0,1)**1.3;q_=D[:,[0,2]]-nk[[0,2]];r_=np.maximum(np.hypot(*q_.T),1e-4);t_=(.052*k)/r_;f_=1-w_*(1-np.minimum(1,t_));D[:,[0,2]]=nk[[0,2]]+q_*f_[:,None];D[:,1]+=w_*.006*k
    dt=Tree(D,T)
    def fdress(X,G,A):
        h,M,O=trims(A,X,G,.030*k,scale=.080*k);y=(A['y'] if sit else X[:,1])/k;arc=A['arc']/k;H=hem_y=m['hem']/k
        for y0,n in zip(ruff,(150,120)):
            # оборка: шов, под ним мелкая сборка
            z=y-(y0+H-.045);t=np.exp(-np.clip(-z,0,1)/.060)*(z<0);h+=k*(.0022*ss(.0035,-.0035,z)*np.exp(-np.clip(-z,0,1)/.05)+t*.0020*np.sin(arc*n+1.7*np.sin(arc*23)));O=O*(1-.40*np.exp(-(z/.0045)**2)*(A['arm']<.5))
        return h,M,O
    def fvest(X,G,A):
        h,M,O=trims(A,X,G,.027*k,scale=.072*k);x=X[:,0];y=X[:,1];ny=piv[ID['neck']];yb=ny[1]-(vkw.get('vn',(0,.20))[1])*k;fr=(X[:,2]>ny[2])&(y<yb+.004)&(y>wy-.036*k)
        # застёжка спереди: шов и парные кромки
        a=np.abs(x);h+=np.where(fr,-.0016*np.exp(-(a/.0016)**2),0)*k;t=fr*(1-ss(.0245*k,.0268*k,a));o=orn((yb-y)/(.072*k),np.clip((a/k-.0035)/.0195,0,1))*(a>.0035*k)*(a<.0235*k)*fr;M=np.maximum(M,t*.5+o*.5*t);h+=t*.0008+o*.0006;return h+(noise3(X,220/k,3)-.5)*.0003,M,O
    # полотно, которое целиком закрыто, выбрасываем
    tm=np.zeros(len(D),bool);tm[tor]=1;lod=[];lov=[]
    def post(q0,arm=False): # что под камзолом и убором не видно — выбросить; рукаву прячем только верх под убором
        if not arm:_,i_,u_,v_=dt.near(q0[0]);q0=hide(*q0,kt,r['at']['edge'],k,.022,extra=dt.at(i_,u_,v_,tm.astype(float)[:,None])[:,0]>.5)
        return hide(*q0,ht,ed,k,.012,.075) if hood else q0
    for q0,q1 in zip(light(D,T,*tri[0]),light(r['V'],r['T'],*tri[1])):
        _,i_,u_,v_=dt.near(q0[0]);ex=dt.at(i_,u_,v_,tm.astype(float)[:,None])[:,0]>.5;a=hide(*q0,kt,r['at']['edge'],k,.022,extra=ex)
        if hood:z=.012;a=hide(*a,ht,ed,k,z,.075);q1=hide(*q1,ht,ed,k,z,.075)
        lod.append(a);lov.append(q1)
    P.append(dict(n='dress',hV=D,hT=T,lo=lod,k=.80,mat=0,at=m['at'],V0=x0,w='skirt',fine=fdress,post=post))
    P.append(dict(n='vest',hV=r['V'],hT=r['T'],lo=lov,k=1.05,mat=1,at=r['at'],w='skirt',fine=fvest))
    P.append(silver(r['V'],r['T'],wy,k,h=.034,pitch=.036,buckle=1.35,arm=(np.abs(r['x0'][:,1]-wy)>.035*k).astype(float) if sit else None))
    if hood:
        e,cy,rx,ry=q['e'],q['cy'],q['rx'],q['ry'];face=np.sqrt((HV[:,0]/rx)**2+((HV[:,1]-cy)/ry)**2)
        def fhood(X,G,A):
            e_=A['edge']/k;f=A['face']<1.9;wd=np.where(f,.020,.024);o=ss(0,.30,1-np.abs((A['along']/(.027*k))%1-.5)*2-(e_-.0045)/.0145)*(e_>.0045);ln=np.exp(-((e_-wd)/.0011)**2)+np.exp(-((e_-.0016)/.0011)**2);return k*(.0011*np.exp(-((e_-.0014)/.0014)**2)+o*.0004+(noise3(X,55/k,2)-.5)*.0016+(noise3(X,190/k,5)-.5)*.0003),np.clip(o+ln*.8,0,1),np.ones(len(X))
        P.append(dict(n='hood',hV=HV,hT=HT,lo=light(HV,HT,*tri[2]),k=1.15,mat=2,at=dict(edge=ed,along=al,face=face),V0=np.asarray(q['V0']),w='hood',fine=fhood));P.append(turban(HV,HT,e,k))
    else:P.append(collar_(sk,mat=0,h=.030))
    P+=boots(sk,bt=(300,90),pants=False)
    return figure(name,sk,P,wy,m['hem'],cz,S,cloth=cloth)
def turban(HV,HT,e,k,seed=4):
    """күндік: полотно, обмотанное вокруг головы поверх кимешека"""
    rng=np.random.default_rng(seed);c=Clay();A=np.linspace(-np.pi,np.pi,37)
    def ring(y0,tl,ph):
        o=[]
        for a in A[:-1]:
            y=y0+tl*np.cos(a-ph);p=HV[(np.abs(HV[:,1]-y)<.010*k)];cz=(p[:,2].max()+p[:,2].min())/2;b=np.arctan2(p[:,0],p[:,2]-cz);r=np.hypot(p[:,0],p[:,2]-cz);z=np.abs((b-a+np.pi)%(2*np.pi)-np.pi)<.30;o.append((a,y,np.percentile(r[z],70) if z.any() else .1*k,cz))
        o=np.array(o);R=o[:,2]
        for _ in range(4):R=(np.roll(R,1)+2*R+np.roll(R,-1))/4
        return np.c_[np.sin(o[:,0])*R,o[:,1],o[:,3]+np.cos(o[:,0])*R],o[:,0]
    for i,(dy,tl,ph,w,out) in enumerate(((.050,.010,.4,.021,.006),(.068,-.012,.9,.022,.014),(.086,.014,2.2,.021,.012),(.102,-.010,-.8,.018,.006))):
        P,a=ring(e[1]+dy*k,tl*k,ph);d=np.c_[np.sin(a),0*a,np.cos(a)];P=P+d*(out*k);P=np.vstack([P,P[:2]]);n=len(P);side=np.array([0,1.,0]);w_=w*k*(1+.18*np.sin(np.linspace(0,12.6,n)+i));c.tube(list(P),w_,np.full(n,.0125*k),side=side,k=.004*k)
    lo=np.array([-.17,e[1]/k+.00,-.24])*k;hi=np.array([.17,e[1]/k+.15,.16])*k;lo[2]+=e[2];hi[2]+=e[2];V,T=c.mesh(lo,hi,.0042*k,mirror=False)
    def fine(X,G,A_):
        a=np.arctan2(X[:,0],X[:,2]-e[2]+.09*k);y=X[:,1]/k;q=np.c_[a*1.1,y*60,0*y];h=(noise3(q,1.6,3)-.5)*.0040+(noise3(np.c_[a*2.2,y*150,0*y],1.5,6)-.5)*.0020;return h*k,np.zeros(len(X)),np.ones(len(X))
    return dict(n='turban',hV=V,hT=T,lo=[thin(V,T,700),thin(V,T,200)],k=1.0,mat=2,w='head',fine=fine)
if __name__=='__main__':
    for n in(sys.argv[1:] or['ayel']):
        if n=='ayel':women('ayel')
        elif n=='boyjet':women('boyjet',hood=False)
        elif n=='qyzbala':women('qyzbala',cloth='koilek_k',sk='k',hood=False,S=1024,tri=((2000,560),(1200,340),(0,0)),vkw=dict(vn=(.050,.15)),ruff=(.30,.16))
