# палуан: шаровары, кушак, сапоги (кожа — teri_p.py)
from kur import *
import f_men,os
from pisir import *
def paluan():
    sk='p';d=pickle.load(open('/home/claude/adam/tk_shalbar_p.pkl','rb'));V=d['V'];T=tris([tuple(f) for f in d['F']]);B=SK_['B'][sk];piv=B['piv'];k=piv[ID['calf_l']][1]/.49;wy0=V[:,1].max();cz=float(piv[ID['spine1']][2]);wy=wy0-.030*k
    bt_=boots(sk,bt=(620,190),top=.40,pants=False);V,T=zapravit(V,T,bt_,piv)
    print('верх штанов',wy0.round(3),'низ',V[:,1].min().round(3),'таз',piv[ID['pelvis']].round(3))
    def fine(X,G,A):return((noise3(X*np.array([1,.45,1]),26/k,8)-.5)*.0042*k+(noise3(X,90/k,3)-.5)*.0010*k,np.zeros(len(X)),np.ones(len(X)))
    P=[dict(n='shalbar',hV=V,hT=T,lo=light(V,T,2300,700),k=1.,mat=5,w='cloth',it=46,fine=fine)]
    arm=np.zeros(len(V));P.append(f_men.sash(V,T,wy,k,arm,h=.115,seed=5));P+=bt_
    figure('paluan',sk,P,wy,.40,cz,1024,cloth='shalbar_p');tugan(wy)
def zapravit(V,T,bt_,piv):
    """шаровары заправлены в голенища: у края сапога ткань уходит внутрь, ниже её нет"""
    from luch import Tree;V=V.copy();drop=np.zeros(len(V),bool)
    for s,b in zip('lr',bt_):
        X,F=b['hV'],b['hT'];a0,a1=piv[ID['foot_'+s]],piv[ID['calf_'+s]];u=(a1-a0)/np.linalg.norm(a1-a0);e1=np.cross(u,[0,0,1.]);e1/=np.linalg.norm(e1);e2=np.cross(u,e1);t=Tree(X,F);hX=(X-a0)@u;top=float(hX.max());print('  голенище',s,'верх от щиколотки, см',round(top*100,1))
        q=np.nonzero((V[:,0]*a0[0]>0)&((V-a0)@u<top+.09))[0];P=V[q]-a0;h=P@u;x,y=P@e1,P@e2
        hh=np.linspace(.06,top-.012,26);an=np.linspace(-np.pi,np.pi,49)[:-1];R=np.zeros((len(hh),48));C=np.zeros((len(hh),2))
        for i,z in enumerate(hh):
            m=np.abs(hX-z)<.012;c=np.array([(X[m]-a0)@e1,(X[m]-a0)@e2]);C[i]=(c.min(1)+c.max(1))/2
            o=a0+u*z+e1*C[i,0]+e2*C[i,1];D=np.cos(an)[:,None]*e1+np.sin(an)[:,None]*e2;g=.2;r=t.ray(o+D*g,-D,.2)[0];R[i]=np.where(r<.2,g-r,np.nan);R[i]=np.where(np.isnan(R[i]),np.nanmedian(R[i]),R[i])
        zi=np.clip(np.interp(h,hh,np.arange(len(hh))),0,len(hh)-1);i0=zi.astype(int).clip(0,len(hh)-2);f=zi-i0;cx=C[i0,0]*(1-f)+C[i0+1,0]*f;cy=C[i0,1]*(1-f)+C[i0+1,1]*f;dx,dy=x-cx,y-cy;r=np.hypot(dx,dy);ai=(np.arctan2(dy,dx)+np.pi)/(2*np.pi)*48;j0=np.floor(ai).astype(int)%48;j1=(j0+1)%48;g=ai-np.floor(ai);Rb=(R[i0,j0]*(1-g)+R[i0,j1]*g)*(1-f)+(R[i0+1,j0]*(1-g)+R[i0+1,j1]*g)*f
        # край ткани пузырится над голенищем: свисает на пару сантиметров снаружи, потом уходит внутрь
        sm=np.array([np.median(r[np.abs(h-z)<.012]) if (np.abs(h-z)<.012).sum()>4 else np.nan for z in h]);dev=np.clip(np.where(np.isnan(sm),0,r-sm),-.016,.016);u_=top+.070-h
        S_=[0,.050,.066,.080,.094,.106,.130];RR=[0,.030,.027,.010,.002,-.0075,-.0095];HH=[.070,.020,-.010,-.016,.007,.002,-.022];ro=np.interp(u_,S_,RR);ho=np.interp(u_,S_,HH);w=ss(0,.050,u_);fd=ss(.100,.06,u_);z0=Rb+ro+dev*.75*fd;r2=np.where(u_<0,r,r*(1-w)+z0*w);h2=np.where(u_<0,h,top+ho);k=r2/np.maximum(r,1e-6);V[q]=a0+np.outer(h2,u)+np.outer(cx+dx*k,e1)+np.outer(cy+dy*k,e2);drop[q[u_>.130]]=1
    keep=~drop[T].all(1);T=T[keep];u_,i=np.unique(T,return_inverse=True);return V[u_],i.reshape(-1,3)
LEG=[ID[n+s] for n in('thigh','calf','foot','toe') for s in('_l','_r')]
def tugan(wy):
    # кушак стягивает пояс: он и верх шаровар держатся за таз, а не тянутся за бёдрами
    f='/home/claude/adam/fg_paluan.pkl';d=pickle.load(open(f,'rb'))
    for r in d['lod']:
        y=r['V'][:,1];k=np.clip((y-(wy-.24))/.17,0,1);k=k*k*(3-2*k);b=r['mat']==7;k=np.where(b,np.clip((y-(wy-.115))/.03,0,1),k);k=np.where((r['mat']==5)|b,k,0);W=r['W'];g=W[:,LEG].sum(1)*k;W[:,LEG]*=(1-k)[:,None];W[:,ID['pelvis']]+=g
        # у голенища ткань идёт за сапогом
        from luch import Tree;X,T,pc=r['V'],r['T'],r['piece'];t=Tree(X,T[(pc>=2)[T].all(1)]);q=np.nonzero(pc==0)[0];dd,i,u,v=t.near(X[q]);w=np.clip((.060-dd)/.030,0,1)*ss(.60,.50,X[q,1]);W[q]=W[q]*(1-w)[:,None]+t.at(i,u,v,W)*w[:,None]
        # кушак и его концы лежат на шароварах
        t=Tree(X,T[(pc==0)[T].all(1)]);q=np.nonzero((pc==1)&(X[:,1]<wy-.05))[0];_,i,u,v=t.near(X[q]);w=ss(wy-.05,wy-.10,X[q,1]);W[q]=W[q]*(1-w)[:,None]+t.at(i,u,v,W)*w[:,None]
        if os.path.exists('/home/claude/adam/poz_p.json'):
            import qat,json;qat._P.clear();qat._P.update(json.load(open('/home/claude/adam/poz_p.json')));from vyvoz_al import SH;n=28;Wn=np.zeros((len(X),n));Wn[:,:min(n,W.shape[1])]=W[:,:n];Wn/=Wn.sum(1)[:,None];X2,W2=qat.fix(X+SH,T,Wn,pc,[([1],[0]),([0],[])],'paluan',np.tile(np.eye(4),(n,1,1)),1.,it=10);r['V']=X2-SH;W[:,:n]=W2
    pickle.dump(d,open(f,'wb'));print('пояс держится за таз')
if __name__=='__main__':paluan()
