# сидящие фигуры: ткань из otyr_t.py -> две лёгкие сетки и картинка. Сетку возвращаем в позу покоя скелета: руки разгибаем, ноги и полы остаются сложенными и держатся за пол
import f_men,f_ayel,kur,qat,os
from kur import *
from otyr import legw27,lbs27
GR=len(NM) # столбец «пол»
NOLEG=[ID[n+s] for n in('thigh','calf','foot','toe') for s in('_l','_r')];ARM=[ID[n+s] for n in('uarm','larm','hand') for s in('_l','_r')];FORE=[ID[n+s] for n in('larm','hand') for s in('_l','_r')]
def prep(cloth,sk):
    d=pickle.load(open(f'/home/claude/adam/tk_{cloth}.pkl','rb'));S=d['sit'];key=sk+'_'+cloth;B=SK_['B'][sk];SK_['B'][key]=dict(piv=S['piv'].copy(),V=S['body'],V0=B['V0'],W=B['W'],M=S['M']);import figura;figura.W27[key]=figura.W27[sk]
    # мерка k берётся по длине голени: оставляем прежнюю
    SK_['B'][key]['piv'][ID['calf_l']][1]=B['piv'][ID['calf_l']][1];return key,d,S
def patch_(cloth,sk,pool=(1.,),floorpad=.0):
    key,d,S=prep(cloth,sk);rel=S['rel'];pv=SK_['B'][sk]['piv'];k=pv[ID['calf_l']][1]/.49;orig=kur.boots
    def boots(sk_,bt=(480,150),pt=(200,70),top=.42,baggy=.86,rob=None,hN=None,pants=True):
        P=orig(sk,bt=bt,pt=pt,top=top,baggy=baggy,rob=None,pants=pants);o=[]
        for p in P:
            sd=p['w'][-1];f=lambda X:lbs27(np.asarray(X,float),legw27(X,sd,pv,k),rel);hV=f(p['hV'])
            lo=[(f(v),t) for v,t in p['lo']]
            if rob is not None and p['n'].startswith('pant'):hV=under(hV,rob,.008*k,.07*k,hN);lo=[(under(v,rob,.012*k,.07*k,hN),t) for v,t in lo]
            hV[:,1]=np.maximum(hV[:,1],S['floor']+.001);lo=[(np.c_[v[:,0],np.maximum(v[:,1],S['floor']+.001),v[:,2]],t) for v,t in lo];o.append(dict(p,hV=hV,lo=lo,w='ground'))
        return o
    def figure(name,sk_,P,wy,hem,cz,S_=1024,cloth=None,rays=(40,20),occ=None):
        t0=time.time();tr=[Tree(p['hV'],p['hT']) for p in P];R=1.4;y=S['floor'];fl=Tree(np.array([[-R,y,-R],[R,y,-R],[R,y,R],[-R,y,R.__float__()]]),np.array([[0,2,1],[0,3,2]]));occ=tr+[Tree(SK_['B'][key]['V'],SK_['F']),fl]
        # где рукав, а где полы: по выкройке
        x0=np.asarray(d['V0']);slv=np.full(len(x0),-1.)
        arm_=np.ravel(np.asarray(d['m']['at']['arm']))>.5
        # рукава и стан — отдельные куски: у сидящего рукав лежит на бедре и на боку, ближайшая точка обманывала, и ткань рвалась, а кайма рукава пачкала колено
        def split_(p):
            T=p['hT'];V=p['hV'];big=arm_.copy()
            for _ in range(3):big[T[big[T].any(1)]]=1
            ar=lambda T_,V_:np.linalg.norm(np.cross(V_[T_[:,1]]-V_[T_[:,0]],V_[T_[:,2]]-V_[T_[:,0]]),axis=1).sum();o=[];tot=ar(T,V)
            for f,n,side in((~arm_[T].all(1),p['n'],0),(big[T].all(1),'slv',1)):
                u,i=np.unique(T[f],return_inverse=True);i=i.reshape(-1,3);h=V[u].copy()
                if side:h[~arm_[u]]-=vnormals(V,T)[u][~arm_[u]]*.0022*k # заход рукава — под станом
                s=ar(i,h)/tot;c=[max(60,int(len(l[1])*s*1.05)) for l in p['lo0']];lo=light(h,i,*c);po=p.get('post')
                if po:lo=[po(l,bool(side)) for l in lo]
                o.append(dict(p,n=n,hV=h,hT=i,lo=lo,ix=u,side=side,at={a:np.asarray(b)[u] for a,b in p['at'].items()},V0=np.asarray(p['V0'])[u]))
            return o
        Q=[]
        for p in P:
            if p['w']=='skirt' and p['n'] in('robe','dress') and len(p['hV'])==len(x0):p['lo0']=light(p['hV'],p['hT'],len(p['lo'][0][1]),len(p['lo'][1][1])) if p.get('post') is None else p['lo'];Q+=split_(p)
            else:Q.append(p)
        P=Q;tr=[Tree(p['hV'],p['hT']) for p in P]
        for p,t in zip(P,tr):p['tree']=t
        for(c,u),g in zip(armplanes(key),(1,-1)):q=(x0-c)@u;slv=np.where((x0[:,0]*g>0)&arm_,np.maximum(slv,np.maximum(q,.05*k)),slv) # рукав отмечен ещё в выкройке
        cT=Tree(d['V'],tris([tuple(f) for f in d['F']]))
        def fine(P_,X,G,A,wh,O):
            h=np.zeros(len(X));M=np.zeros(len(X));D=np.ones(len(X))
            for i,p in enumerate(P):
                q=wh==i
                if p.get('fine') and q.any():a,b,c=p['fine'](X[q],G[q],{n:v[q] for n,v in A.items()});h[q]=a;M[q]=b;D[q]=c
            if 'arm' in A:s_=ss(.3,.7,np.ravel(A['arm']));o_=np.maximum(np.asarray(O),.05);D*=1+s_*((1-(1-o_)*.38)/o_-1) # рукав движется: тень от позы, в которой шили, на нём не к месту
            return h,dict(m=M,_ao=D)
        out=[]
        for L in range(2):
            for p,t in zip(P,tr):
                p['V'],p['T']=p['lo'][L]
                if p.get('V0') is not None:_,i_,u_,v_=t.near(p['V']);p['flat']=t.at(i_,u_,v_,np.asarray(p['V0']))
            r=bake(P,S_ if L==0 else S_//4,occ,rays=rays[L],fine=fine,pad=(5,2)[L]);X=r['V'];pc=r['piece'];T_=r['T'];W=np.zeros((len(X),len(NM)+1));sm=np.zeros(len(X));sk1=np.zeros(len(X),bool)
            for i,p in enumerate(P):
                q=pc==i;w=p['w']
                if not q.any():continue
                if w=='ground':W[q,GR]=1
                elif w=='belt':W[np.ix_(np.nonzero(q)[0],[ID['pelvis'],ID['spine1']])]=[.45,.55]
                elif w=='head':W[q,ID['head']]=1
                elif w=='hood':W[q,:GR]=bodyw(key,X[q],only=lambda V_,W_:W_[:,NOH[1:]].sum(1)<.5,k=8);sm[q]=1
                else:W[q,:GR]=bodyw(key,X[q],only=lambda V_,W_:W_[:,NOH].sum(1)<.5);sm[q]=1;sk1[q]=w=='skirt'
            def cloth_(Xq,w,t_=cT,ix=slice(None),side=None): # вес, с каким ткань платья идёт за телом
                _,i_,u_,v_=t_.near(Xq);sl=t_.at(i_,u_,v_,slv[ix][:,None])[:,0];cy=t_.at(i_,u_,v_,x0[ix])[:,1];torso=ss(.035*k,-.03*k,sl)
                # на полах не бывает веса рук, на рукаве — веса ног
                a=w[:,FORE].sum(1)*torso;w[:,FORE]*=(1-torso)[:,None];w[:,ID['spine1']]+=a;low=ss(wy-.05*k,wy-.16*k,cy)*torso;a=w[:,ARM].sum(1)*low;w[:,ARM]*=(1-low)[:,None];w[:,ID['pelvis']]+=a
                sh=pv[ID['uarm_l']][1];UA=[ID['uarm_l'],ID['uarm_r']];la=ss(sh-.010*k,sh-.070*k,cy)*torso;a=w[:,UA].sum(1)*la;w[:,UA]*=(1-la)[:,None];w[:,ID['spine2']]+=a # бок под мышкой руку не слушает: камзол не рвётся, когда рука поднята
                lg=w[:,NOLEG].sum(1);w[:,NOLEG]=0;w[:,ID['pelvis']]+=lg*torso;w[:,ID['hand_l']]+=0;g=ss(wy-.045*k,wy-.19*k,cy)*torso;w*=(1-g)[:,None];w[:,GR]+=g;return w/np.maximum(w.sum(1),1e-9)[:,None]
            stan=next((p for p in P if 'ix' in p and not p['side']),None)
            if L==0 and stan is not None:
                        # вес считаем один раз по всей ткани и сглаживаем целиком: у шва стан и рукав получают одно и то же
                        AC=ARM+[ID['clav_l'],ID['clav_r']];cv=np.asarray(d['V'],float);w0_=np.zeros((len(cv),GR+1));w0_[arm_,:GR]=bodyw(key,cv[arm_],only=lambda V_,W_:(W_[:,AC].sum(1)>.5)&(W_[:,NOH].sum(1)<.5));w0_[~arm_,:GR]=bodyw(key,cv[~arm_],only=lambda V_,W_:(W_[:,ARM].sum(1)<.6)&(W_[:,NOH].sum(1)<.5));Wall=smoothw(cv,cT.T,cloth_(cv,w0_),16)
            for i,p in enumerate(P):
                q=pc==i
                if p['w']!='skirt' or not q.any():continue
                if 'ix' in p:
                    _,i_,u_,v_=p['tree'].near(X[q]);W[q]=p['tree'].at(i_,u_,v_,Wall[p['ix']]);sm[q]=0
                elif stan is not None:_,i_,u_,v_=stan['tree'].near(X[q]);W[q]=stan['tree'].at(i_,u_,v_,Wall[stan['ix']]);sm[q]=0 # камзол идёт ровно за платьем под ним: платье его не прорезает и в глубоком наклоне
                else:W[q]=cloth_(X[q],W[q])
            lg=W[:,NOLEG].sum(1);W[:,NOLEG]=0;W[:,ID['pelvis']]+=lg
            W=smoothw(X,T_,W,8,mask=sm);hd=np.isin(pc,[i for i,p in enumerate(P) if p['w']=='hood'])
            if hd.any():
                # убор лежит на плечах: идёт за тканью под ним, иначе платье прорезает его, когда рука поднята
                un=np.isin(pc,[i for i,p in enumerate(P) if p['w']=='skirt']);tu=T_[un[T_].all(1)];ut=Tree(X,tu);un_=vnormals(X,tu);dd,i_,u_,v_=ut.near(X[hd]);W[hd]=ut.at(i_,u_,v_,W)
                # и нигде не ближе пяти миллиметров к тому, что под ним: камзол со спины не вылезает
                nn=ut.at(i_,u_,v_,un_);nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None];gap=((X[hd]-ut.at(i_,u_,v_,X))*nn).sum(1);low_=X[hd][:,1]<pv[ID['neck']][1]+.02*k;add=np.where(low_&(dd<.05*k),np.clip(.0065*k-gap,0,.012*k),0);X[hd]+=nn*add[:,None]
                Wh=smoothw(X,T_,W,(16,5)[L],mask=hd.astype(float));u=Wh[hd];up=ss(pv[ID['neck']][1]+.045*k,pv[ID['neck']][1]+.105*k,X[hd][:,1]);u*=(1-up)[:,None];u[:,ID['head']]+=up;W[hd]=u/u.sum(1)[:,None]
            # слои: камзол на платье, кимешек на обоих — проверка на настоящих позах
            if os.environ.get('QAT','1')=='1':
                wh=lambda f:[i for i,p in enumerate(P) if f(p)];pl=wh(lambda p:'ix' in p);kz=wh(lambda p:p['w']=='skirt' and 'ix' not in p);hu=wh(lambda p:p['w']=='hood');bl=wh(lambda p:p['w']=='belt');lay=[]
                if kz:lay.append((kz,wh(lambda p:'ix' in p and not p['side'])))
                if bl and (kz or pl): # пояс лежит на камзоле (или на шапане) и гнётся вместе с ним
                    lb=kz or wh(lambda p:'ix' in p and not p['side']);tu=T_[np.isin(pc,lb)[T_].all(1)];ut=Tree(X,tu);qb=np.isin(pc,bl);_,i_,u_,v_=ut.near(X[qb]);W[qb]=ut.at(i_,u_,v_,W);W=smoothw(X,T_,W,(10,4)[L],mask=qb.astype(float));lay.append((bl,lb))
                if hu:lay.append((hu,pl+kz))
                us_=np.zeros(GR+1,bool);us_[ARM+[ID['clav_l'],ID['clav_r']]]=1
                if lay:X,W=qat.fix(X,T_,W,pc,lay,name,np.where(us_[:,None,None],np.concatenate([rel,np.eye(4)[None]]),np.eye(4)),k,it=10)
            # разгибаем руки: точка в покое та, что в позе даёт ткань
            o4=np.argsort(-W,1)[:,:4];k4=np.zeros_like(W);np.put_along_axis(k4,o4,np.take_along_axis(W,o4,1),1);W=k4/k4.sum(1)[:,None]
            Rl=np.concatenate([rel,np.eye(4)[None]]);use=np.zeros(GR+1,bool);use[ARM+[ID['clav_l'],ID['clav_r']]]=1;Rl=np.where(use[:,None,None],Rl,np.eye(4));A=np.einsum('ij,jkl->ikl',W,Rl);Ai=np.linalg.inv(A);det=np.linalg.det(A[:,:3,:3]);X2=np.einsum('ikl,il->ik',Ai[:,:3,:],np.c_[X,np.ones(len(X))]);N2=np.einsum('ilk,il->ik',A[:,:3,:3],r['N']);N2/=np.maximum(np.linalg.norm(N2,axis=1),1e-9)[:,None]
            W2=np.zeros((len(X),len(NM)+2*NC));W2[:,:GR+1]=W;r['V']=X2;r['N']=N2;r['W']=W2;r['mat']=np.array([p['mat'] for p in P])[pc];out.append(r);print(name,'подробность',L,'граней',len(T_),'точек',len(X),'сжатие костей до',round(float(det.min()),2),round(time.time()-t0,1),flush=True)
        pickle.dump(dict(lod=out,sk=sk,wy=wy,hem=hem,cz=cz,cloth=cloth or name,floor=S['floor'],kind=S['kind']),open(f'/home/claude/adam/fg_{name}.pkl','wb'));pl=out[0]['planes'];q=lambda n:(pl[n]*255).astype(np.uint8);cv2.imwrite(f'/home/claude/adam/fg_{name}.jpg',np.vstack([np.hstack([q('nx'),q('ny')]),np.hstack([q('ao'),q('m')])]),[1,85]);return out
    for m in(f_men,f_ayel):m.boots=boots;m.figure=figure
    return key
def er_s():men_('er_s','er_s','m',belt='kumis',hemtop=.42,chest=.255)
def men_(name,cloth,sk,**k):key=patch_(cloth,sk);f_men.men(name,cloth,key,sit=True,**k)
def qart_s():men_('qart_s','qart_s','m',quilt=.0011,belt='belbeu',chest=.30,vw=.118)
def bala_s():men_('bala_s','bala_s','k',tri=(3000,850),belt='belbeu',hemtop=.46,width=.030,scale=.078,bt=(380,120))
def ayel_s():key=patch_('koilek_s','f');f_ayel.women('ayel_s',cloth='koilek_s',sk=key,sit=True,tri=((3200,900),(1500,420),(1700,480)))
def ayel_t():key=patch_('koilek_t','f');f_ayel.women('ayel_t',cloth='koilek_t',sk=key,sit=True,tri=((3000,850),(1500,420),(1700,480)))
def qyz_s():key=patch_('koilek_ks','k');f_ayel.women('qyz_s',cloth='koilek_ks',sk=key,hood=False,sit=True,tri=((2400,680),(1200,340),(0,0)),vkw=dict(vn=(.050,.15)),ruff=(.30,.16))
if __name__=='__main__':
    for n in sys.argv[1:]:globals()[n]()
