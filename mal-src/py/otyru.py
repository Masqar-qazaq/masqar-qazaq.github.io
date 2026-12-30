# сесть и лечь: ведём тело, а лапы стоят на земле — колени и локти находим сами (обратная кинематика)
from ittor3 import *
def arc(u,v):
    u=u/np.linalg.norm(u);v=v/np.linalg.norm(v);c=u@v;w=np.cross(u,v)
    if c<-.9999:return -np.eye(3)
    K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]);return np.eye(3)+K+K@K/(1+c)
def limb(Gp,S,a,b,T,hint):
    l1,l2=np.linalg.norm(a),np.linalg.norm(b);d=T-S;D=np.linalg.norm(d);e=d/D;D=np.clip(D,abs(l1-l2)*1.002+1e-6,(l1+l2)*.9985);x=(l1*l1-l2*l2+D*D)/(2*D);h=np.sqrt(max(0,l1*l1-x*x));n=hint-e*(hint@e);n/=np.linalg.norm(n)+1e-9;K=S+e*x+n*h;G1=arc(Gp@a,K-S)@Gp;G2=arc(G1@b,S+e*D-K)@G1;return G1,G2,K,S+e*D
class Body:
    """собирает кадр: мировой поворот каждой кости"""
    def __init__(s,r):s.r=r;s.n=len(r.names);s.off=np.array([r.pivot[i]-r.pivot[p] if p>=0 else r.pivot[i]*0 for i,p in enumerate(r.parent)]);s.v=lambda a,b:r.pivot[ID[b]]-r.pivot[ID[a]]
    def frame(s,root,rel,feet,world={}):
        """root — где таз; rel — {кость: поворот к родителю}; feet — {лапа: (запястье или пятка, пальцы, куда смотрит сустав)}"""
        r=s.r;G=[None]*s.n;O=np.zeros((s.n,3));leg={}
        for i,nm in enumerate(r.names):
            p=r.parent[i]
            if p<0:G[i]=rel.get(nm,np.eye(3));O[i]=root;continue
            O[i]=O[p]+G[p]@s.off[i];side=nm[-1];base=nm[:-2]
            if base=='FrontLeg1' or base=='BackLeg1':
                f=base[:-1];W_,To,hint=feet[f+side];G1,G2,K,E=limb(G[p],O[i],s.v(f+'1_'+side,f+'2_'+side),s.v(f+'2_'+side,f+'3_'+side),W_,hint);toe=('FrontToe_' if f[0]=='F' else 'BackToe_')+side;G3=arc(G2@s.v(f+'3_'+side,toe),To-E)@G2;leg[f+side]=(G1,G2,G3);G[i]=G1;continue
            if base in('FrontLeg2','BackLeg2'):G[i]=leg[base[:-1]+side][1];continue
            if base in('FrontLeg3','BackLeg3'):G[i]=leg[base[:-1]+side][2];continue
            if nm in world:G[i]=world[nm];continue
            G[i]=G[p]@rel.get(nm,np.eye(3))
        q=[m2q(G[i] if r.parent[i]<0 else G[r.parent[i]].T@G[i]) for i in range(s.n)];return q,root-r.pivot[0],O,G
sm=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1));mix=lambda a,b,t:np.asarray(a,float)*(1-t)+np.asarray(b,float)*t
# порода: наклон спины сидя; как высоко таз и грудь лёжа; сколько разводит задние
FORM=dict(tobet=dict(sit=.90,hip=.185,lie=.262,chest=.300,out=1.55,hw=.034,pad=.040),tazy=dict(sit=.98,hip=.140,lie=.170,chest=.225,out=1.65,hw=.017,pad=.020),mysyq=dict(sit=1.02,hip=.046,lie=.064,chest=.074,out=1.50,hw=.0095,pad=.010))
TB=('Tail1','Tail2','Tail3','Tail4','Tail5')
def tail_down(r,sl,yaw=0.):
    '''хвост по земле назад: у каждой кости свой покой, поэтому доворачиваем её собственный отрезок'''
    C=[r.pivot[ID[k]] for k in TB]+[r.pivot[ID['Tail5']]*2-r.pivot[ID['Tail4']]];o=[]
    for i,k in enumerate((1.,.75,.30,0.,0.)):u=C[i+1]-C[i];a=np.arctan2(-u[2],-u[1]);o.append(roty(yaw)@rotx(np.pi/2-sl*k-a)) # отрезок висит под углом a к отвесу
    return o
def lay(r,breed,n=13,sit=5):
    F=FORM[breed];B=Body(r);p=lambda k:r.pivot[ID[k]].copy();P0=r.pivot[0].copy();sh=p('FrontLeg1_L');toF=p('FrontToe_L');wr=p('FrontLeg3_L');toB=p('BackToe_L');hk=p('BackLeg3_L');hip=p('BackLeg1_L');lm=np.linalg.norm((toB-hk)[1:]);lf=np.linalg.norm((p('FrontLeg3_L')-p('FrontLeg2_L')));lu=np.linalg.norm(p('FrontLeg2_L')-p('FrontLeg1_L'));lp=np.linalg.norm((toF-wr)[1:]);S_=(sh-P0)*V(0,1,1);Hp=(hip-P0)*V(0,1,1)
    # сидя: плечо над передними лапами, таз у земли, спина дугой — грудь положе таза
    f1,f2=dict(tobet=(.13,.13),tazy=(.19,.21),mysyq=(.10,.16))[breed];p1,p2=p('spine1')-P0,p('spine2')-p('spine1');sh_=(sh-p('spine2'))*V(0,1,1);arm=lambda a:rotx(-a)@(p1+rotx(f1)@(p2+rotx(f2)@sh_));a1=F['sit'];hipy=F['hip'];reach=toF[1]+(sh[1]-toF[1])*dict(tobet=.97,tazy=.95,mysyq=.99)[breed]
    for _ in range(60): # наклон подбираем так, чтобы передние были почти прямые
        R1=rotx(-a1);y1=hipy-(R1@Hp)[1];top=arm(a1)[1]+y1;a1+=.4*(reach-top)/np.linalg.norm(S_)
    z1=sh[2]-.012-arm(a1)[2];C1=V(0,y1,z1)
    # лёжа: грудь на земле, локти у груди, предплечья вперёд
    a2=np.arcsin(np.clip((F['chest']-F['lie'])/np.linalg.norm(p('spine2')-P0),-.5,.5));R2=rotx(-a2);C2=V(0,F['lie'],z1-.10*np.linalg.norm(S_));sh2=C2+R2@(sh-P0);ely=F['hw']*1.25;ez=sh2[2]-np.sqrt(max(1e-4,lu**2-(sh2[1]-ely)**2))*.98;wz=ez+lf*.985
    Q=[];R=[];tr=[]
    for k in range(n):
        u=k/(n-1);us=sit/(n-1)
        if k<=sit:t=k/sit;g=sm(t);y=mix(P0[1],C1[1],sm(t*1.05));z=mix(P0[2],C1[2],sm(t));a=a1*sm(t*.98+.0);w=0
        else:t=(k-sit)/(n-1-sit);w=sm(t);y=mix(C1[1],C2[1],w);z=mix(C1[2],C2[2],w);a=mix(a1,a2,w)
        root=V(0,y,z);sr=sm(k/sit) if k<=sit else 1-w
        nod=a-(f1+f2)*sr-a2*w # на сколько голову вернуть к горизонту
        rel={'wolfhound':rotx(-a),'spine1':rotx(f1*sr),'spine2':rotx(f2*sr),'Neck1':rotx(nod*.22-.05*sr),'Neck2':rotx(nod*.18),'Neck3':rotx(nod*.16),'Head':rotx(nod*.44-.11*sr)}
        # хвост: сидя и лёжа — по земле назад
        low=1. if k>=sit else sm(k/sit);bt=root+rotx(-a)@(r.pivot[ID['Tail1']]-P0);Lt=np.linalg.norm(p('Tail3')-p('Tail1'));sl=np.arcsin(np.clip((bt[1]-F['hw']*1.1)/(Lt*1.15),-.2,1.));wd={}
        tail=tail_down(r,sl)
        for i,nm in enumerate(('Tail1','Tail2','Tail3','Tail4','Tail5')):wd[nm]=q2m(slerp(m2q(rotx(.25+.05*i)),m2q(tail[i]),low))
        feet={}
        for s,q in((1,'L'),(-1,'R')):
            m=V(s,1,1);G2=rotx(-a);H_=root+G2@((hip-P0)*m)
            # задние: шагнули вперёд, пятка легла
            d=.12 if s>0 else 0.;f=sm((k/sit-d)/(1-.12)) if k<=sit else 1.;hs=V(hk[0]*1.35,F['hw'],C1[2]+(R1@Hp)[2]+.10*lm);ts=hs+V(.10*lm,toB[1]-F['hw'],lm*.99);hop=np.sin(np.pi*np.clip((k/sit-d)/.88,0,1))*.10*lm if k<sit else 0
            hh=mix(hk,hs,f);tt=mix(toB,ts,f)+V(0,hop,0);hh=hh+V(0,hop*.8,0)
            if k>sit:hl=V(hk[0]*F['out']*1.75,F['hw'],C2[2]+(R2@Hp)[2]-.10*lm);tl=hl+V(.22*lm,toB[1]-F['hw'],lm*.96);hh=mix(hs,hl,w);tt=mix(ts,tl,w)
            hint=mix(V(.0,.25,1),mix(V(.20,.75,1),V(.70,.45,1),w),f if k<=sit else 1.);feet['BackLeg'+q]=(hh*m,tt*m,hint*m)
            # передние: стоят, потом шагают вперёд
            e=.18 if s<0 else 0.;v=0. if k<=sit else sm((t-e)/(1-.18));wl=V(wr[0]*1.12,F['hw'],wz);tw=wl+V(0,toF[1]-F['hw'],lp*.98);up=np.sin(np.pi*np.clip((t-e)/.82,0,1))*.10*lf if k>sit else 0
            ww=mix(wr,wl,v)+V(0,up,0);tf=mix(toF,tw,v)+V(0,up*.8,0);feet['FrontLeg'+q]=(ww*m,tf*m,mix(V(.02,-.15,-1),V(.25,-.75,-1),v)*m)
        paws={x:roty(0.) for x in('FrontToe_L','FrontToe_R','BackToe_L','BackToe_R')};wd.update(paws);qv,rv,O,G=B.frame(root,rel,feet,wd);Q.append(qv);R.append(rv);tr.append(O)
    Q=np.array(Q)
    for i in range(1,n):
        m=(Q[i]*Q[i-1]).sum(-1)<0;Q[i][m]*=-1
    return dict(Q=Q,R=np.array(R),T=3.3),tr
def dream(r,breed,c,tr):
    """клубок, а у кошки ещё «буханка» и умывание: одиночные кадры"""
    F=FORM[breed];B=Body(r);p=lambda k:r.pivot[ID[k]].copy();P0=r.pivot[0];wr=p('FrontLeg3_L');toF=p('FrontToe_L');toB=p('BackToe_L');hk=p('BackLeg3_L');lm=np.linalg.norm((toB-hk)[1:]);lf=np.linalg.norm(p('FrontLeg3_L')-p('FrontLeg2_L'));lu=np.linalg.norm(p('FrontLeg2_L')-p('FrontLeg1_L'));lp=np.linalg.norm((toF-wr)[1:]);O={};C2=tr[-1][0]
    one=lambda q,R_:dict(Q=np.array([q]),R=np.array([R_]),T=1.)
    hang=lambda root,a,sl,yaw=0.:dict(zip(TB,tail_down(r,sl,yaw)))
    def dry(root,rel):
        far={x+q:(V(0,-9,0),V(0,-9,1),V(0,0,1)) for x in('FrontLeg','BackLeg') for q in 'LR'};q,_,Ow,G=B.frame(root,rel,far);return Ow,G
    # клубок влево: спина дугой, нос у бедра, лапы внутрь
    lo=F['lie']*.94;ys=dict(tobet=(.46,.68,.50,.50,.48,.52),tazy=(.48,.68,.47,.47,.47,.55),mysyq=(.52,.76,.46,.46,.44,.36))[breed];root=C2*V(0,0,1)+V(0,lo,0);rel={'wolfhound':rotx(.06),'spine1':roty(ys[0]),'spine2':roty(ys[1])@rotx(.10)};
    dn=dict(tobet=(.42,.34,.20,-.62),tazy=(.62,.52,.30,-1.05),mysyq=(.52,.42,.20,-.62))[breed]
    for k,nm in enumerate(('Neck1','Neck2','Neck3','Head')):rel[nm]=roty(ys[2+k])@rotx(dn[k])
    Ow,G=dry(root,rel);g=G[ID['spine2']];inn=g@V(1,0,0);fw=g@V(0,0,1);feet={};gp=G[0];hf=F['hw']
    for s,q in((1,'L'),(-1,'R')):
        S=Ow[ID['FrontLeg1_'+q]];W_=S+(inn*(.62 if s>0 else .95)+fw*-.10)*lu*.95;W_[1]=hf*(1. if s>0 else 1.6);T_=W_+(inn*.35-fw*.94)*lp*.98;T_[1]=toF[1]*(1. if s>0 else 1.5);feet['FrontLeg'+q]=(W_,T_,inn*.2-fw+V(0,-.3,0))
        H_=Ow[ID['BackLeg1_'+q]];K=H_+V(.62 if s>0 else 1.02,0,-.10)*lm*1.15;K[1]=hf*(1. if s>0 else 1.5);T_=K+V(.30,0,.95)*lm*.98;T_[1]=toB[1]*(1. if s>0 else 1.4);feet['BackLeg'+q]=(K,T_,V(.55 if s>0 else .2,.35,1))
    bt=Ow[ID['Tail1']];sl=np.arcsin(np.clip((bt[1]-hf*1.1)/(np.linalg.norm(p('Tail3')-p('Tail1'))*1.15),-.2,1.));wd=hang(root,0,sl,-.35);yw=dict(tobet=(-.35,-.95,-1.60,-2.05,-2.40),tazy=(-.35,-1.0,-1.7,-2.2,-2.6),mysyq=(-.35,-.95,-1.60,-2.10,-2.50))[breed]
    for i,nm in enumerate(TB):wd[nm]=roty(yw[i])@tail_down(r,sl)[i]
    q,R_,Oc,_=B.frame(root,rel,feet,wd);O['curl']=one(q,R_);O['_curl']=Oc
    if breed=='mysyq':
        n=len(c['Q']);a=0. # буханка: предплечья под грудь, кисти подвёрнуты
        def of(k):q=c['Q'][k];return{nm:q2m(q[ID[nm]]) for nm in r.names if not nm.startswith(('Front','Back'))}
        rel=of(n-1);root=tr[-1][0]-V(0,.004,0);Ow,G=dry(root,rel);feet={}
        for s,q in((1,'L'),(-1,'R')):
            S=Ow[ID['FrontLeg1_'+q]];el=V(S[0]*1.05,hf*1.2,S[2]-lu*.55);W_=V(S[0]*.55,hf*1.1,el[2]+lf*.80);T_=W_+V(-s*.35,0,-.93)*lp*.9;T_[1]=hf;feet['FrontLeg'+q]=(W_,T_,V(s*.6,-.5,-1));hh=tr[-1];feet['BackLeg'+q]=(hh[ID['BackLeg3_'+q]]*V(.86,1,1)+V(0,0,.006),hh[ID['BackToe_'+q]]*V(.80,1,1)+V(0,0,.004),V(s*.5,.5,1))
        q,R_,_,_=B.frame(root,{k:v for k,v in rel.items()},feet);O['loaf']=one(q,R_)
        # умывание: сидит, левая лапа у рта
        rel=of(5);root=tr[5][0];rel['Neck1']=rel['Neck1']@rotx(.42)@roty(.10);rel['Neck2']=rel['Neck2']@rotx(.34);rel['Head']=rel['Head']@rotx(.30)@roty(.16);Ow,G=dry(root,rel);h=ID['Head'];M_=Ow[h]+G[h]@V(0,-.012,.060);feet={}
        for q in 'LR':feet['BackLeg'+q]=(tr[5][ID['BackLeg3_'+q]],tr[5][ID['BackToe_'+q]],V(.2*(1 if q=='L' else -1),.75,1))
        feet['FrontLegR']=(tr[5][ID['FrontLeg3_R']],tr[5][ID['FrontToe_R']],V(-.02,-.15,-1));T_=M_+V(.004,-.004,.006);W_=T_+V(.010,-lp*.90,-lp*.25);feet['FrontLegL']=(W_,T_,V(.55,-.8,-.25));q,R_,_,_=B.frame(root,rel,feet,{x:np.eye(3) for x in('FrontToe_R','BackToe_L','BackToe_R')});O['groom']=one(q,R_)
    return O
if __name__=='__main__':
    from kino3 import show,G_
    for b in sys.argv[1:] or['tobet']:
        r,m,sh,B=whole(b,1);c,tr=lay(r,b);O=dream(r,b,c,tr);Oc=O.pop('_curl');print(b,'клубок: голова',Oc[ID['Head']].round(3),'бедро',Oc[ID['BackLeg1_L']].round(3),'плечо',Oc[ID['FrontLeg1_L']].round(3),'хвост',Oc[ID['Tail5']].round(3))
        k=dict(sit=dict(c,Q=c['Q'][5:6],R=c['R'][5:6]),lie=dict(c,Q=c['Q'][12:],R=c['R'][12:]),**O);show(r,B,k,'dream_'+b,1,G_[b])
