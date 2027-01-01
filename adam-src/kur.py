# сборка любой фигуры из кусков: подробные вещи -> две лёгкие сетки, одна картинка, кости и цепочки подола
from kamzol import *
from figura import *
def legw(X,sd,sk,k):
    piv=SK_['B'][sk]['piv'];y=X[:,1]/k;n=len(X);w=np.zeros((n,len(NM)));kn=ss(.56,.42,y);an=ss(.115,.050,y);z=(X-piv[ID['foot_'+sd]])@np.array([.14*(1 if sd=='l' else -1),0,.99])/k;to=ss(.085,.150,z)*an;hp=ss(.80,.92,y);q=1-hp*.6;w[:,ID['pelvis']]=hp*.6;w[:,ID['thigh_'+sd]]=q*(1-kn);w[:,ID['calf_'+sd]]=q*kn*(1-an);w[:,ID['foot_'+sd]]=q*an*(1-to);w[:,ID['toe_'+sd]]=q*to;return w
NOH=[ID[n] for n in('head','fa_l','fa_r','fb_l','fb_r','th_l','th_r')]
def figure(name,sk,P,wy,hem,cz,S=1024,cloth=None,rays=(40,20),occ=None):
    """P: dict(n,hV,hT,lo=[(V,T),(V,T)],k,mat,at,V0,w,fine) -> fg_<name>.pkl"""
    t0=time.time();piv=SK_['B'][sk]['piv'];k=piv[ID['calf_l']][1]/.49;tr=[Tree(p['hV'],p['hT']) for p in P];occ=occ or tr+[Tree(SK_['B'][sk]['V'],SK_['F'])]
    for p,t in zip(P,tr):p['tree']=t
    def fine(P_,X,G,A,wh,O):
        h=np.zeros(len(X));M=np.zeros(len(X));D=np.ones(len(X))
        for i,p in enumerate(P):
            q=wh==i
            if p.get('fine') and q.any():a,b,c=p['fine'](X[q],G[q],{n:v[q] for n,v in A.items()});h[q]=a;M[q]=b;D[q]=c
            if 'lift' in p and q.any():o_=np.maximum(np.asarray(O)[q],.05);s_=ss(.3,.7,np.ravel(A['arm'])[q]) if 'arm' in A else 1.;D[q]*=1+s_*((1-(1-o_)*p['lift'])/o_-1) # подвижному рукаву тень от позы покоя ни к чему
        return h,dict(m=M,_ao=D)
    out=[]
    for L in range(2):
        for p,t in zip(P,tr):
            p['V'],p['T']=p['lo'][L]
            if p.get('V0') is not None:_,i_,u_,v_=t.near(p['V']);p['flat']=t.at(i_,u_,v_,np.asarray(p['V0']))
        r=bake(P,S if L==0 else S//4,occ,rays=rays[L],fine=fine,pad=(5,2)[L]);X=r['V'];pc=r['piece'];W=np.zeros((len(X),len(NM)));sm=np.zeros(len(X));sk_=np.zeros(len(X),bool);rg=np.zeros(len(X))
        for i,p in enumerate(P):
            q=pc==i;w=p['w']
            if not q.any():continue
            if callable(w):W[q]=w(X[q])
            elif w=='belt':W[np.ix_(np.nonzero(q)[0],[ID['pelvis'],ID['spine1']])]=[.45,.55]
            elif w[:3]=='leg':W[q]=legw(X[q],w[-1],sk,k)
            elif w=='head':W[q,ID['head']]=1
            elif w=='hood':W[q]=bodyw(sk,X[q],only=lambda V_,W_:W_[:,NOH[1:]].sum(1)<.5,k=8);sm[q]=1
            else:W[q]=bodyw(sk,X[q],only=lambda V_,W_:W_[:,NOH].sum(1)<.5);sm[q]=1;sk_[q]=w=='skirt'
        T_=r['T'];W=smoothw(X,T_,W,max(p_.get('it',10) for p_ in P),mask=sm);hd=np.isin(pc,[i for i,p in enumerate(P) if p['w']=='hood'])
        if hd.any():
            # убор: руки почти не тянут его, верх целиком за головой, переход мягкий
            if L==0: # убор идёт за тканью платья под ним: поднятая рука его не прорезает
                cv=np.asarray(P[0]['hV'],float);Wc=smoothw(cv,tr[0].T,bodyw(sk,cv,only=lambda V_,W_:W_[:,NOH].sum(1)<.5),14)
            _,i_,u_,v_=tr[0].near(X[hd]);W[hd]=tr[0].at(i_,u_,v_,Wc);Wh=smoothw(X,T_,W,(16,5)[L],mask=hd.astype(float));u=Wh[hd];up=ss(piv[ID['neck']][1]+.045*k,piv[ID['neck']][1]+.105*k,X[hd][:,1]);u*=(1-up)[:,None];u[:,ID['head']]+=up;W[hd]=u/u.sum(1)[:,None]
        armw=W[:,[ID[n+s] for n in('uarm','larm','hand') for s in('_l','_r')]].sum(1);W2=np.zeros((len(X),len(NM)+2*NC));W2[:,:len(NM)]=W;g=sk_&(X[:,1]<wy+.02)&(armw<.30)
        if g.any():W2[g]=skirtw(sk,X[g],W[g],wy-.03*k,(wy+hem)/2-.02,hem,cz)
        r['W']=W2;r['mat']=np.array([p['mat'] for p in P])[pc];out.append(r);print(name,'подробность',L,'граней',len(r['T']),'точек',len(X),round(time.time()-t0,1),flush=True)
    pickle.dump(dict(lod=out,sk=sk,wy=wy,hem=hem,cz=cz,cloth=cloth or name),open(f'/home/claude/adam/fg_{name}.pkl','wb'));pl=out[0]['planes'];q=lambda n:(pl[n]*255).astype(np.uint8);cv2.imwrite(f'/home/claude/adam/fg_{name}.jpg',np.vstack([np.hstack([q('nx'),q('ny')]),np.hstack([q('ao'),q('m')])]),[1,85]);return out
def hide(V,T,tree,edge,k,inside=.034,reach=.055,extra=None):
    # чего под верхней вещью не видно никогда, того и не рисуем: не прорежет и не стоит ничего
    n=vnormals(tree.V,tree.T);d,i,u,v=tree.near(V);g=tree.at(i,u,v,n);s=((V-tree.at(i,u,v))*g).sum(1);e=tree.at(i,u,v,np.asarray(edge)[:,None])[:,0];h=(d<reach*k)&(s<.002*k)&(e>inside*k)
    if extra is not None:h&=extra
    q=T[~h[T].all(1)];u_,j=np.unique(q,return_inverse=True);return V[u_],j.reshape(-1,3)
def light(V,T,n,m,border=True):f=thin_border if border else thin;return[f(V,T,n),f(V,T,m)]
def boots(sk,bt=(480,150),pt=(200,70),top=.42,baggy=.86,rob=None,hN=None,pants=True):
    piv=SK_['B'][sk]['piv'];k=piv[ID['calf_l']][1]/.49;b,p=leg(sk,top=top,baggy=baggy)
    if rob is not None:
        from f_er import slim
        p=(slim(under(p[0],rob,.010*k,.09*k,hN),piv,k),p[1])
    fb=lambda X,G,A:((noise3(X,34/k,6)-.5)*.0016+(noise3(X,120/k,7)-.5)*.0007,np.zeros(len(X)),np.ones(len(X)));fp=lambda X,G,A:((noise3(X*np.array([1,.4,1]),30/k,8)-.5)*.004,np.zeros(len(X)),np.ones(len(X)));o=[]
    l0,l1=thin(*b,bt[0]),thin(*b,bt[1]);o+=[dict(n='bootL',hV=b[0],hT=b[1],lo=[l0,l1],k=.95,mat=3,w='leg_l',fine=fb),dict(n='bootR',hV=flip(b)[0],hT=flip(b)[1],lo=[flip(l0),flip(l1)],k=.95,mat=3,w='leg_r',fine=fb)]
    if pants:l0,l1=thin(*p,pt[0]),thin(*p,pt[1]);o+=[dict(n='pantL',hV=p[0],hT=p[1],lo=[l0,l1],k=.55,mat=5,w='leg_l',fine=fp),dict(n='pantR',hV=flip(p)[0],hT=flip(p)[1],lo=[flip(l0),flip(l1)],k=.55,mat=5,w='leg_r',fine=fp)]
    return o
def silver(V,T,wy,k,h=.036,th=.0055,pitch=.040,buckle=1.,arm=None,seg=(30,14)):
    """пояс с серебряными бляхами"""
    hi,lo,inf=band(V,T,wy,h=h*k,th=th*k,arm=arm);l1=band(V,T,wy,h=h*k,th=th*k,seg=seg[1],arm=arm)[1];c=inf['c'];q=h/.050
    def fine(X,G,A):
        an=np.arctan2(X[:,0],X[:,2]-c[1]);r=np.interp(an,inf['A'],inf['R'],period=2*np.pi);u=an*r/k;v=(X[:,1]-wy)/k;w=pitch;x=((u/w+.5)%1.-.5)*w;R=.0165*q;pl=ss(R,R-.0015,np.hypot(x,v));ring=np.exp(-((np.hypot(x,v)-R*.70)/.0012)**2);bw=.031*buckle*q;buck=ss(bw,bw-.0015,np.maximum(np.abs(u)*.80,np.abs(v)*1.28))*(np.abs(u)<.045*buckle*q);inner=ss(bw*.66,bw*.63,np.maximum(np.abs(u)*.80,np.abs(v)*1.28));pl=np.where(np.abs(u)<.046*buckle*q,0,pl);star=orn(u/(.052*q)+.25,.5+v/(.06*q));h_=pl*.0016+ring*pl*.0008+buck*.0024-buck*inner*.0010+buck*inner*star*.0009+.0007*np.exp(-((np.abs(v)-h*.41)/.0010)**2);return h_*k,np.clip(np.maximum(pl,buck),0,1),np.ones(len(X))
    return dict(n='belt',hV=hi[0],hT=hi[1],lo=[lo,l1],k=1.25,mat=4,w='belt',fine=fine)
def collar_(sk,mat=2,k=1.1,**kw):
    c,l0=collar(sk,**kw);l1=collar(sk,**{**kw,'seg':11})[1];piv=SK_['B'][sk]['piv'];return dict(n='collar',hV=c[0],hT=c[1],lo=[l0,l1],k=k,mat=mat,w='skin',fine=lambda X,G,A:((noise3(X,170,9)-.5)*.0005-.0010*np.exp(-((np.arctan2(X[:,0],X[:,2]-piv[ID['neck']][2])-.10)/.05)**2),np.zeros(len(X)),np.ones(len(X))))
