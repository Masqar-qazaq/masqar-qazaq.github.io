# руки всадника для вида его глазами: кулаки с поводом и рукава → adam.json, ключ kol. Запуск: python3 kol_kz.py
import numpy as np,numba,sys;sys.path[:0]=['/home/claude/adam/kz','/home/claude/adam']
import json,pickle,base64,io,cv2
from scipy.ndimage import gaussian_filter1d,map_coordinates
from scipy.spatial import cKDTree
from PIL import Image
from kozgal import NM,ID
S_=pickle.load(open('/home/claude/adam/suyek.pkl','rb'));B_=S_['B']['m'];piv=np.array(B_['piv']);M1=np.array(json.load(open('/home/claude/adam/kz/poza.json'))['stoit']['M']).reshape(27,3,4)
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9);sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mr=np.array([-1,1,1.])
# ---------- халат у плеча в той же позе: верх рукава уходит под него, чтобы сверху не было видно открытого края трубы
def halat():
    f=pickle.load(open('/home/claude/adam/fg_er.pkl','rb'))['lod'][0];w=f['W'][:,:27].astype(float);w=w/np.maximum(w.sum(1,keepdims=True),1e-9);V=np.asarray(f['V'],float);T=np.asarray(f['T'],int);P=np.einsum('ij,jkl,il->ik',w,M1,np.c_[V,np.ones(len(V))]);a=M1[ID['uarm_l']]@np.r_[piv[ID['uarm_l']],1];T=T[(np.linalg.norm(P[T].mean(1)-a,axis=1)<.26)];N=np.zeros_like(P);n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);
    for k in range(3):np.add.at(N,T[:,k],n)
    return P,T,nrm(N),w
def luch_(o,d,P,T,lo,hi):  # ближайшая наружная грань по лучу: (расстояние, грань, веса) или None
    a=P[T[:,0]];e1=P[T[:,1]]-a;e2=P[T[:,2]]-a;h=np.cross(d,e2);D=(e1*h).sum(1);ok=np.abs(D)>1e-12;D=np.where(ok,D,1);s=o-a;u=(s*h).sum(1)/D;q=np.cross(s,e1);v=(d*q).sum(1)/D;t=(e2*q).sum(1)/D;out=(np.cross(e1,e2)*d).sum(1)>0;g=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(t>lo)&(t<hi)&out
    if not g.any():return None
    i=np.nonzero(g)[0];i=i[np.argmin(t[i])];return t[i],i,(1-u[i]-v[i],u[i],v[i])
# ---------- рукав: крупные складки оставить, мелкую рябь разгладить, край сделать ровным, с подгибом
def rukav(seed=0,NR=54,NA=40):
    j=pickle.load(open('/home/claude/adam/kz/jeng_l.pkl','rb'));q=j['V'].reshape(j['NL'],j['NA'],3);W=j['W'].reshape(j['NL'],j['NA'],27)
    f_=lambda a,b:gaussian_filter1d(gaussian_filter1d(q,a,axis=1,mode='wrap'),b,axis=0,mode='nearest')
    g=f_(5,6)+(f_(2.3,2.8)-f_(5,6))*1.5+(f_(1.15,1.25)-f_(2.3,2.8))*.80  # крупные складки выразительнее, мелкая рябь тише
    # сглаживание стягивает трубу к оси — вернуть полноту
    c=g.mean(1,keepdims=True);r0=np.linalg.norm(q-q.mean(1,keepdims=True),axis=2).mean(1);r1=np.linalg.norm(g-c,axis=2).mean(1);g=c+(g-c)*(gaussian_filter1d(r0/r1,3,mode='nearest'))[:,None,None]
    n,m=q.shape[:2];tj=np.linspace(0,n-1,NR);ti=np.arange(NA)*m/NA;J_,I_=np.meshgrid(tj,ti,indexing='ij');G=np.stack([map_coordinates(np.concatenate([g[...,k],g[:,:1,k]],1),[J_,I_],order=1) for k in range(3)],2);v=tj/(n-1)
    # верх: первое кольцо спрятано на 8 мм под халат, дальше ткань рукава лежит на 3 мм поверх него и отходит в свои складки
    CP,CT,CN,CW=halat();KW=np.zeros((NR,NA,27));KN=np.zeros((NR,NA,3));KK=np.zeros((NR,NA))
    for a in range(NR):
        if v[a]>.17:break
        c_=G[a].mean(0);R=np.full(NA,np.nan);rr=np.linalg.norm(G[a]-c_,axis=1)
        for i in range(NA):
            u_=(G[a,i]-c_)/rr[i];z=luch_(c_,u_,CP,CT,.02,rr[i]+.045)
            if z:R[i]=z[0];KW[a,i]=sum(z[2][k]*CW[CT[z[1],k]] for k in range(3));KN[a,i]=nrm(sum(z[2][k]*CN[CT[z[1],k]] for k in range(3)));KK[a,i]=1
        ok=~np.isnan(R);print('кольцо',a,'v',v[a].round(3),'нашлось',ok.sum(),'из',NA,'халат',np.nanmean(R).round(4) if ok.any() else '-','рукав',rr.mean().round(4))
        if not ok.any():continue
        x=np.arange(NA);R=np.interp(x,x[ok],R[ok],period=NA);off=-.008+.011*sm(0,.035,v[a]);k=(1-sm(.07,.165,v[a]))*gaussian_filter1d(ok.astype(float),1.2,mode='wrap');rt=gaussian_filter1d(R,.6,mode='wrap')+off;u_=(G[a]-c_)/rr[:,None];G[a]=c_+u_*(rr*(1-k)+np.minimum(rt,rr+.03)*k)[:,None]
    # манжета: ровное кольцо вокруг запястья
    wr=M1[ID['hand_l']]@np.r_[piv[ID['hand_l']],1];el=M1[ID['larm_l']]@np.r_[piv[ID['larm_l']],1];d=nrm(wr-el);C=G.mean(1);k=sm(.80,.93,v)
    for a in range(NR):
        if k[a]<=0:continue
        p=G[a]-C[a];l=p@d;p=p-l[:,None]*d;rr=np.linalg.norm(p,axis=1);ang=np.arctan2(p@nrm(np.cross(d,[0,1,0])),p@np.cross(nrm(np.cross(d,[0,1,0])),d));R=.0440+.0035*np.cos(ang-.4)+.0011*np.sin(ang*5+1)+.0008*np.sin(ang*9);u=nrm(p);s_=C[a]@d-wr@d;ax=wr+d*s_;cc=C[a]*(1-k[a])+(ax+np.array([0,-.006,0]))*k[a];G[a]=cc+u*(rr*(1-k[a])+R*k[a])[:,None]+d*(l*(1-k[a]))[:,None]
    # подгиб внутрь, чтобы у края была толщина
    E=G[-1];ce=E.mean(0);T1=ce+(E-ce)*.965+d*.0022;T2=ce+(E-ce)*.90-d*.004;T3=ce+(E-ce)*.86-d*.035;G=np.concatenate([G,T1[None],T2[None],T3[None]]);v=np.r_[v,1.,1.,1.]
    G=np.concatenate([G,G[:,:1]],1);n,m=G.shape[:2];du=np.gradient(G,axis=0);dv=np.zeros_like(G);dv[:,1:-1]=G[:,2:]-G[:,:-2];dv[:,0]=dv[:,-1]=G[:,1]-G[:,-2];N=nrm(np.cross(dv,du));out=(G-G[:,:-1].mean(1,keepdims=True));
    if (N*out)[:NR].sum()<0:N=-N
    kn=(1-sm(.05,.15,v[:NR]))[:,None]*np.c_[KK,KK[:,:1]];N[:NR]=nrm(N[:NR]*(1-kn[...,None])+np.concatenate([KN,KN[:,:1]],1)*kn[...,None])
    F=[]
    for a in range(n-1):
        for b in range(m-1):i=a*m+b;F+=[(i,i+1,i+m+1),(i,i+m+1,i+m)]
    F=np.array(F);a_,b_,c_=(G.reshape(-1,3)[F[:,k]] for k in range(3));
    if (np.cross(b_-a_,c_-a_)*N.reshape(-1,3)[F[:,0]]).sum()<0:F=F[:,::-1]
    U=np.stack(np.broadcast_arrays(np.linspace(0,1,m)[None],v[:,None]),2)
    # веса: верх — как у халата у плеча, дальше плечо, локоть, предплечье
    s=v;L=j['sl'];se=np.interp(0,[0],[0]);V0=j['V0'].reshape(j['NL'],j['NA'],3).mean(1);ie=np.argmin(np.linalg.norm(V0-piv[ID['larm_l']],axis=1))/(j['NL']-1);w=np.zeros((n,m,27));k=sm(ie-.13,ie+.13,s);w[...,ID['uarm_l']]=(1-k)[:,None];w[...,ID['larm_l']]=k[:,None];w0=W[0].mean(0);t=1-sm(.0,.16,s);w=w*(1-t)[:,None,None]+w0*t[:,None,None];kw=((1-sm(.08,.20,v[:NR]))[:,None]*np.c_[KK,KK[:,:1]])[...,None];w[:NR]=w[:NR]*(1-kw)+np.concatenate([KW,KW[:,:1]],1)*kw
    return G.reshape(-1,3),N.reshape(-1,3),U.reshape(-1,2),F,w.reshape(-1,27)
# ---------- кисть
def kist():
    import qol;d=pickle.load(open('/home/claude/adam/kz/fist.pkl','rb'));V=d['V'][qol.HV];N=d['N'][qol.HV];W=np.array(B_['W'])[qol.HV];k=W[:,ID['larm_l']]/np.maximum(W[:,[ID[n] for n in('larm_l','hand_l','fa_l','fb_l','th_l')]].sum(1),1e-9);w=np.zeros((len(V),27));w[:,ID['larm_l']]=k;w[:,ID['hand_l']]=1-k;u0,u1=qol.u0,qol.u1;U=(qol.HU-u0)/(u1-u0)*.96+.02;T=np.asarray(qol.HT)
    from collections import Counter
    vid=np.asarray(qol.HV);c=Counter();
    for t in T:
        for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):c[tuple(sorted((vid[a],vid[b])))]+=1
    bd=[(a,b) for t in T for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])) if c[tuple(sorted((vid[a],vid[b])))]==1];ax=nrm(piv[ID['larm_l']]-piv[ID['hand_l']]);V=list(V);N=list(N);U=list(U);w=list(w);F=[tuple(t) for t in T];new={}
    def cop(i,k):
        if (i,k) not in new:p=np.array(V[i]);q=piv[ID['hand_l']]+ax*((p-piv[ID['hand_l']])@ax);new[(i,k)]=len(V);V.append(q+(p-q)*(1-.10*k)+ax*.035*k);N.append(N[i]);U.append(U[i]);z=np.zeros(27);z[ID['larm_l']]=1;w.append(z)
        return new[(i,k)]
    for a,b in bd:
        for k in(0,1):
            a0,b0=(a,b) if k==0 else(cop(a,1),cop(b,1));a1,b1=cop(a,k+1),cop(b,k+1);F+=[(b0,a0,a1),(b0,a1,b1)]
    return np.array(V),np.array(N),np.array(U),np.array(F),np.array(w),d
def skin(V,W,M=M1):return np.einsum('ij,jkl,il->ik',W,M,np.c_[V,np.ones(len(V))])
def unskin(V,N,W,M=M1):
    A=np.einsum('ij,jkl->ikl',W,M);I=np.linalg.inv(A[:,:,:3]);return np.einsum('ikl,il->ik',I,V-A[:,:,3]),nrm(np.einsum('ikl,il->ik',I,N))
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def pack(V,U,N,W,T,mat,ao,mirror=False):
    if mirror:
        n=len(V);W2=W.copy();
        for a in NM:
            if a.endswith('_l'):b=a[:-2]+'_r';W2[:,ID[b]]=W[:,ID[a]];W2[:,ID[a]]=W[:,ID[b]]
        V=np.r_[V,V*mr];N=np.r_[N,N*mr];U=np.r_[U,U];W=np.r_[W,W2];T=np.r_[T,T[:,::-1]+n];ao=np.r_[ao,ao]
    o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1);w=w/w.sum(1)[:,None];x=np.floor(w*255+.5).astype(int);x[:,0]+=255-x.sum(1);n=len(V);E=np.c_[np.round(np.clip(ao,0,1)*255),np.zeros(n),np.full(n,mat),np.zeros(n)].astype(np.uint8)
    return dict(n=n,P=b64(np.round(V*8000).astype('<i2').T.copy()),U=b64(np.round(np.clip(U,0,1)*65535).astype('<u2').T.copy()),N=b64(np.round((nrm(N)+1)*127.5).astype(np.uint8).T.copy()),B=b64(o.astype(np.uint8).T.copy()),W=b64(x.astype(np.uint8).T.copy()),E=b64(E.T.copy()),I=b64(T.astype('<u2')))
def webp(im,q):b=io.BytesIO();Image.fromarray(im).save(b,'WEBP',quality=q,method=6);return base64.b64encode(b.getvalue()).decode()
if __name__=='__main__':
    import shutil,os
    G,GN,GU,GF,GW=rukav();V,N,U,T,W,d=kist();H=skin(V,W);R=np.einsum('ij,jkl->ikl',W,M1)[:,:,:3];HN=nrm(np.einsum('ikl,il->ik',R,N))
    # тень: сколько неба закрыто рукавом и самой кистью
    import luch;tr=[(G,GF),(H,T)];VV=np.r_[G,H];TT=np.r_[GF,T+len(G)]
    from luch import Tree,ao as ao_
    t=Tree(VV,TT);ag=ao_(G,GN,[t],64,.16,.0,bias=.0022);ah=ao_(H,HN,[t],64,.10,.0,bias=.0016)
    gb,gn=unskin(G,GN,GW);J=dict(jeng=pack(gb,GU,gn,GW,GF,0,ag),hand=pack(V,U,N,W,T,3,ah))
    # путь повода сквозь кулак, в осях кости кисти (в покое): снизу у мизинца — вверх под большой палец
    P=d['P'];A=d['A'];c=[np.mean([P[f'{k}_0{i}_l'] for i in(1,2,3)],0)+A['n']*.004 for k in('pinky','ring','middle','index')];i=c[3];th=P['thumb_03_l'];J['strap']=np.round(np.array([c[0]-A['t']*.022,c[0],c[1],c[2],i,i+A['t']*.010+A['n']*.010,i+A['t']*.012+A['n']*.030]),4).tolist()
    S=128;y,x=np.mgrid[0:S,0:S]/(S-1.);m=np.zeros((S,S),np.float32);cu=(y>.868)&(y<=1)
    from buiym import ORN
    o=cv2.resize(ORN.astype(np.float32),(256,128));v_=(y-.885)/.100;u_=(x*3)%1;oi=o[np.clip((v_*127).astype(int),0,127),np.clip((u_*255).astype(int),0,255)]*(v_>.06)*(v_<.94);m=np.where(cu,np.clip(.42+.56*oi,0,1),0);flat=np.full((S,S),.5,np.float32);im=np.vstack([np.hstack([flat,flat]),np.hstack([np.ones((S,S),np.float32),m])]);J['tex']=dict(S=S,a=webp((im*255).round().astype(np.uint8),90))
    import qol;from teri import SK,SKP;J['skin']=webp(qol.skin(SKP+'skins/'+SK['middleage_asian_male'] if 'middleage_asian_male' in SK else SKP+'skins/'+SK['m'],(.74,.62,.52),512),84)
    p='/home/claude/adam/adam.json';Q=json.load(open(p));Q['kol']=J;open(p,'w').write(json.dumps(Q,separators=(',',':')));pickle.dump(dict(G=G,GN=GN,GF=GF,H=H,HN=HN,T=T,ag=ag,ah=ah,U=GU),open('/home/claude/adam/kz/kol.pkl','wb'));print('рукав точек',J['jeng']['n'],'кисть',J['hand']['n'],'всего',len(json.dumps(J))//1024,'КБ; тени',ag.min().round(2),ah.min().round(2),'кожа',len(J['skin'])//1024)
