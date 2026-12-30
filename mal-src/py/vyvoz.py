# всё в один mal.json: сетки, скелеты, движения, позы, картинки
import json,base64,sys,os
OUT=os.environ.get('OUT','/home/claude/mal/out/');TACK=not os.environ.get('NOTACK') # NOTACK=1 — без седла
from geo import *
import poses,tex
if TACK:from er import er
import tobeles
def b64(a):return base64.b64encode(a.tobytes()).decode()
def mesh(m):
    P=np.round(m['P']*8000).astype('<i2');D=np.round(np.clip(m['D'],-1.02,1.02)*32000).astype('<i2');n=len(P);B=np.zeros((n,4),np.uint8);W=np.zeros((n,4),np.uint8)
    for i,w in enumerate(m['W']):
        x=np.array([q for _,q in w]);x=np.floor(x/x.sum()*255+.5).astype(int);x[0]+=255-x.sum()
        for k,(j,_) in enumerate(w):B[i,k]=j;W[i,k]=x[k]
    UV=np.round(np.clip(np.c_[m['UV'][:,0],1-m['UV'][:,1]],0,1)*65535).astype('<u2');E=np.c_[np.round(np.clip(m['ao'],0,1)*255),np.round(np.clip(m['flex'],0,1)*255),m['mat'],np.round(m.get('rigid',np.zeros(n))*255)].astype(np.uint8)
    # по столбцам сжимается лучше
    has=np.abs(D).sum(1)>0;return dict(n=n,P=b64(P.T.copy()),U=b64(UV.T.copy()),B=b64(B.T.copy()),W=b64(W.T.copy()),E=b64(E.T.copy()),D=b64(D.T.copy()),I=b64(m['T'].astype('<u2')))
K_='Camelus_'
def quat(Q):
    Q=np.array(Q,float);Q=np.where(Q[...,3:]<0,-Q,Q);return b64(np.round(Q[...,:3]*32767).astype('<i2').transpose(1,2,0).copy()) # кость, ось, кадр
def clip(c):return dict(n=len(c['Q']),T=round(c['T'],3),Q=quat(c['Q']),R=np.round(np.array(c['R'])*1000).astype(int).ravel().tolist())
def still(q,t):return dict(n=1,T=1,Q=quat([q]),R=np.round(np.array(t)*1000).astype(int).tolist())
def pace(r,c,hoofs):
    """шаг: сколько метров зверь проходит за один круг движения — по копыту, пока оно на земле"""
    v=[];n=len(c['Q'])
    for j,p in hoofs:
        H=[];
        for q,t in zip(c['Q'],c['R']):
            G,O,S=r.fk(q,t);i=r.id[j];H.append(O[i]+G[i]@(np.array(p,float)-r.pivot[i]))
        H=np.array(H);dz=(np.roll(H[:,2],-1)-H[:,2])/(c['T']/n);low=H[:,1]<H[:,1].min()+.025;low&=np.roll(low,-1);v.append(-np.median(dz[low]) if low.any() else 0)
    return float(np.median(v)),[round(float(x),2) for x in v]
if __name__=='__main__':
    out={};r=pony();A='animation/quadraped/'
    hoofs=[('Horse_Hoof_L',poses.SOLE['L']),('Horse_Hoof_R',poses.SOLE['R']),('Horse_Hoof_back_L',poses.SOLB['L']),('Horse_Hoof_back_R',poses.SOLB['R'])]
    cl={};sp={}
    for k,f,n in(('walk','pony_walk',20),('trot','pony_trot',12),('gallop','pony_gallop',16)):
        full=r.clip(A+f+'.dae');sp[k],e=pace(r,full,hoofs);print(k,'скорость м/с',round(sp[k],2),e,'круг',round(full['T'],2));cl[k]=clip(r.clip(A+f+'.dae',n=n))
    for k,f,n in(('idle','pony_idle_a',16),('idle2','pony_idle_b',16)):cl[k]=clip(r.clip(A+f+'.dae',n=n))
    P,_=poses.horse_poses(r)
    for k in('graze','grazeL','grazeR'):cl[k]=still(*P[k])
    Q,t=P['paw'];cl['paw']=dict(n=len(Q),T=.95,Q=quat(Q),R=np.round(np.tile(t,(len(Q),1))*1000).astype(int).ravel().tolist())
    for k,c in tobeles.clips(r).items():cl[k]=clip(c)
    lod=[horse(l)[1] for l in(0,1)];lod[1]['ao']=np.where(lod[1]['mat']==0,occlude(lod[1],lod[1]),1)
    # седло со сбруей — в конце той же сетки: у неосёдланных хвост просто не рисуется
    ride=None;nb=[int(m['T'].size) for m in lod]
    for l in((0,1) if TACK else ()):
        body=outward(pack(r.soup()[0]));e=er(body,r,l);e['ao']=occlude(e,join(body,e));lod[l]=join(lod[l],e);print('сбруя',l,len(e['P']),len(e['T']))
        if l==0:ride=dict(seat=[round(float(x),4) for x in er.seat],stir=[round(float(x),4) for x in er.stir],bit=[[round(float(x),4) for x in b] for b in er.bit],w=[[int(j),round(float(x),4)] for j,x in er.w])
    out['horse']=dict(**(dict(ride=ride) if TACK else {}),names=[n.replace('Horse_','') for n in r.names],parent=r.parent,pivot=np.round(r.pivot,4).ravel().tolist(),speed={k:round(v,3) for k,v in sp.items()},clips=cl,lod=[dict(mesh(m),**(dict(k=k) if TACK else {})) for m,k in zip(lod,nb)])
    # верблюд
    r2=camel();cl={};sp={};hoofs=[(K_+'Hoof_L',[.19,0,.38]),(K_+'Hoof_R',[-.19,0,.38]),(K_+'Hoof_back_L',[.17,0,-.48]),(K_+'Hoof_back_R',[-.17,0,-.48])]
    for k,f,n in(('walk','camel_walk',16),('trot','camel_trot',16)):
        full=r2.clip(A+f+'.dae');sp[k],e=pace(r2,full,hoofs);print('верблюд',k,'скорость м/с',round(sp[k],2),e,'круг',round(full['T'],2));cl[k]=clip(r2.clip(A+f+'.dae',n=n))
    cl['idle']=clip(r2.clip(A+'camel_idle_01.dae',n=10));cl['idle2']=clip(r2.clip(A+'camel_idle_02.dae',n=14));cl['down']=clip(r2.clip(A+'camel_idle_04.dae',times=np.linspace(.25,2.95,15)));cl['sit']=clip(r2.clip(A+'camel_sit.dae',n=8))
    P2,_=poses.camel_poses(r2)
    for k in('graze','browse'):cl[k]=still(*P2[k])
    out['camel']=dict(names=[n.replace(K_,'') for n in r2.names],parent=r2.parent,pivot=np.round(r2.pivot,4).ravel().tolist(),speed={k:round(v,3) for k,v in sp.items()},clips=cl,lod=[mesh(camel_(l)[1]) for l in(0,1)])
    b=r2.soup()[0];tex.save(tex.camels(b['UV'],b['T']),OUT+'camel.webp');out['wool']=base64.b64encode(open(OUT+'camel.webp','rb').read()).decode()
    b=r.soup()[0];tex.save(tex.horses(b['UV'],b['T']),OUT+'coat.webp');out['coat']=base64.b64encode(open(OUT+'coat.webp','rb').read()).decode()
    s=json.dumps(out,separators=(',',':'));open(OUT+'mal.json','w').write(s);import gzip;print('mal.json',len(s)//1024,'КБ, сжатый',len(gzip.compress(s.encode()))//1024,'КБ',{k:len(json.dumps(v))//1024 for k,v in out.items()})
