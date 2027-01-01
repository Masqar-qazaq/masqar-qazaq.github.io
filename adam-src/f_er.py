# мужчина в шапане
from figura import *
def slim(P,piv,k):
    # под полами штанов всё равно не видно: бедро и колено делаем тоньше, чтобы не прорезали халат
    P=P.copy();y=P[:,1];a,b,c=piv[ID['thigh_l']],piv[ID['calf_l']],piv[ID['foot_l']];t=np.where(y>b[1],(y-b[1])/(a[1]-b[1]),(y-b[1])/(b[1]-c[1]));C=np.where((y>b[1])[:,None],b+(a-b)*np.clip(t,0,1.3)[:,None],b+(c-b)*np.clip(-t,0,1)[:,None]);C[:,1]=y;s=1-.42*ss(.36*k,.52*k,y);return C+(P-C)*s[:,None]
def run(name='er',cloth='er',sk='m',tri=(4300,1250),bt=(480,150),pt=(200,70),quilt=0.,S=1024,hemtop=.42,width=.036,pouch=True,beltk=1.):
    t0=time.time();d=pickle.load(open(f'/home/claude/adam/tk_{cloth}.pkl','rb'));V,F,m=d['V'],d['F'],d['m'];piv=SK_['B'][sk]['piv'];k=piv[ID['calf_l']][1]/.49;rob=Tree(V,F);hN_=vnormals(rob.V,rob.T);eg_=m['at']['edge'][:,None]
    def cov(q):
        for _ in range(2):
            d_,i_,u_,v_=rob.near(q);b_=rob.at(i_,u_,v_);g_=rob.at(i_,u_,v_,hN_);g_/=np.maximum(np.linalg.norm(g_,axis=1),1e-9)[:,None];e_=rob.at(i_,u_,v_,eg_)[:,0];mg=(.005+.50*np.clip(e_,0,.040))*k;s_=((q-b_)*g_).sum(1);on=(d_<.045*k)&(s_>-mg);q=q.copy();q[on]-=g_[on]*(s_+mg)[on][:,None]
        return q
    wy=m['wy'];cz=float(piv[ID['spine1']][2])
    # правая пола уходит под левую: вдоль разреза пришиваем полоску внахлёст
    boot,pant=leg(sk,top=hemtop,baggy=.86);ar=m['at']['arm'];hi,lo,inf=band(V,F,wy,h=.050*k*beltk,th=.006*k,arm=ar);ny=float(np.ravel(m['ny'])[-2] if np.size(m['ny'])==3 else m['ny'])
    sh=patch(sk,lambda p:(abs(p[0])<.112*k and p[1]>ny-.255*k and p[1]<ny+.030*k and (p[2]>piv[ID['neck']][2]-.02*k or p[1]>ny-.050*k)),out=.0065*k)
    # у воротника рубаха срезана ровно, по шву
    nn=piv[ID['head']]-piv[ID['neck']];nn[0]=0;nn/=np.linalg.norm(nn);sh=slice_(sh[0],sh[1],piv[ID['neck']]+nn*.0085*k,nn)
    sh=(cov(sh[0]),sh[1]);sv,st_=refine(sh[0],sh[1],2);sv=cov(sv)
    pant=(slim(under(pant[0],rob,.010*k,.09*k,hN_),piv,k),pant[1])
    ch,cl=collar(sk)
    P=[dict(n='robe',V0=V,hV=rob.V,hT=rob.T,at=m['at'],k=1.),dict(n='belt',hV=hi[0],hT=hi[1],k=1.25),dict(n='shirt',hV=sv,hT=st_,k=.8),dict(n='bootL',hV=boot[0],hT=boot[1],k=.95),dict(n='bootR',hV=flip(boot)[0],hT=flip(boot)[1],k=.95),dict(n='pantL',hV=pant[0],hT=pant[1],k=.55),dict(n='pantR',hV=flip(pant)[0],hT=flip(pant)[1],k=.55),dict(n='collar',hV=ch[0],hT=ch[1],k=1.1)]
    lod=[]
    for L in range(2):
        r=thin_border(V,F,tri[L]);b=thin(*boot,bt[L]);p=thin(*pant,pt[L]);s=thin_border(cov(sh[0]),sh[1],(190,60)[L]);B_=lo if L==0 else band(V,F,wy,h=.050*k*beltk,th=.006*k,seg=14,arm=ar)[1]
        lod.append([r,B_,s,b,flip(b),p,flip(p),cl if L==0 else collar(sk,seg=11)[1]])
    occ=[rob,Tree(*hi),Tree(boot[0],boot[1]),Tree(*flip(boot)),Tree(pant[0],pant[1]),Tree(*flip(pant)),Tree(SK_['B'][sk]['V'],SK_['F']),Tree(*ch)]
    def fine(P,X,G,A,wh,O):
        h=np.zeros(len(X));M=np.zeros(len(X));D=np.ones(len(X));q=wh==0;a={n:v[q] for n,v in A.items()};a['step']=a['step'];h[q],M[q],D[q]=trims(a,X[q],G[q],width*k,quilt=quilt,scale=.088*k)
        # пояс: кожа с серебряными бляхами и пряжкой
        q=wh==1;c=inf['c'];an=np.arctan2(X[q][:,0],X[q][:,2]-c[1]);r=np.interp(an,inf['A'],inf['R'],period=2*np.pi);u=an*r/k;v=(X[q][:,1]-wy)/k/beltk;w=.052;x=(u/w+.5)%1.-.5;x=x*w;pl=ss(.0165,.0150,np.hypot(x,v));ring=np.exp(-((np.hypot(x,v)-.0115)/.0012)**2);buck=ss(.031,.0295,np.maximum(np.abs(u)*.80,np.abs(v)*1.28))*(np.abs(u)<.045);inner=ss(.0205,.0195,np.maximum(np.abs(u)*.80,np.abs(v)*1.28));pl=np.where(np.abs(u)<.046,0,pl);star=orn(u/.052+.25,.5+v/.06);h[q]=pl*.0016+ring*pl*.0008+buck*.0024-buck*inner*.0010+buck*inner*star*.0009+.0007*np.exp(-((np.abs(v)-.0205)/.0010)**2);M[q]=np.clip(np.maximum(pl,buck),0,1)
        q=(wh==2);h[q]=(noise3(X[q]*np.array([1,.35,1]),46,3)-.5)*.0030+(noise3(X[q],150,4)-.5)*.0006;q=(wh>=3)&(wh<=4);h[q]=(noise3(X[q],34,6)-.5)*.0016+(noise3(X[q],120,7)-.5)*.0007;q=(wh>4)&(wh<7);h[q]=(noise3(X[q]*np.array([1,.4,1]),30,8)-.5)*.004
        q=wh==7;h[q]=(noise3(X[q],170,9)-.5)*.0005-.0010*np.exp(-((np.arctan2(X[q][:,0],X[q][:,2]-piv[ID['neck']][2])-.10)/.05)**2)
        return h*1.,dict(m=M,_ao=D)
    out=[]
    for L in range(2):
        for p,(v,t) in zip(P,lod[L]):p['V'],p['T']=v,t
        # выкройка халата — по несмятому полотну: кусков меньше, складки не режут её
        _,i_,u_,v_=rob.near(P[0]['V']);P[0]['flat']=rob.at(i_,u_,v_,np.asarray(d.get('V0',V)))
        r=bake(P,S if L==0 else S//4,occ,rays=(40,20)[L],fine=fine,pad=(5,2)[L]) if L==0 else None
        if L==1:
            # дальняя сетка берёт свою картинку вчетверо меньше
            r=bake(P,S//4,occ,rays=20,fine=fine,pad=2)
        X=r['V'];pc=r['piece'];W=bodyw(sk,X,only=lambda V_,W_:W_[:,[ID[n] for n in('head','fa_l','fa_r','fb_l','fb_r','th_l','th_r')]].sum(1)<.5);rb=pc==0;leg_=(pc>=3)&(pc<7)
        # рукава не цепляются за бок: у туловища нет веса рук ниже подмышки, и наоборот
        W[pc==1]=0;W[pc==1,ID['pelvis']]=.45;W[pc==1,ID['spine1']]=.55
        for i in range(len(X)):
            if leg_[i]:
                s='l' if pc[i] in(3,5) else 'r';y=X[i,1]/k;w=np.zeros(len(NM));kn=ss(.56,.42,y);an=ss(.115,.050,y);z=(X[i]-piv[ID['foot_'+s]])@np.array([.14*(1 if s=='l' else -1),0,.99])/k;to=ss(.085,.150,z)*an;hp=ss(.80,.92,y);w[ID['pelvis']]=hp*.6;q=1-hp*.6;w[ID['thigh_'+s]]=q*(1-kn);w[ID['calf_'+s]]=q*kn*(1-an);w[ID['foot_'+s]]=q*an*(1-to);w[ID['toe_'+s]]=q*to;W[i]=w
        T_=r['T'];W=smoothw(X,T_,W,10,mask=(rb|(pc==2)).astype(float));armw=W[:,[ID[n+s] for n in('uarm','larm','hand') for s in('_l','_r')]].sum(1)
        W2=np.zeros((len(X),len(NM)+2*NC));W2[:,:len(NM)]=W;g=rb&(X[:,1]<wy+.02)&(armw<.30);W2[g]=skirtw(sk,X[g],W[g]*(1-0),wy-.03*k,(wy+m['hem'])/2-.02,m['hem'],cz)
        r['W']=W2;r['mat']=np.array([0,4,2,3,3,5,5,2])[pc];out.append(r);print('подробность',L,'граней',len(r['T']),'точек',len(X),round(time.time()-t0,1),flush=True)
    pickle.dump(dict(lod=out,sk=sk,wy=wy,hem=m['hem'],cz=cz),open(f'/home/claude/adam/fg_{name}.pkl','wb'));pl=out[0]['planes'];q=lambda n:(pl[n]*255).astype(np.uint8);cv2.imwrite(f'/home/claude/adam/fg_{name}.jpg',np.vstack([np.hstack([q('nx'),q('ny')]),np.hstack([q('ao'),q('m')])]),[1,85]);return out
if __name__=='__main__':run()
