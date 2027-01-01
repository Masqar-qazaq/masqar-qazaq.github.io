# вырезаем шаги, бег и стоянки, замыкаем в круг
from kozgal import *
import cv2
from scipy.ndimage import gaussian_filter1d
S=pickle.load(open('/home/claude/adam/suyek.pkl','rb'))['B']
def rotY(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def slerp(a,b,t):
    d=(a*b).sum(-1,keepdims=True);b=np.where(d<0,-b,b);d=np.abs(d).clip(0,1);th=np.arccos(d);s=np.sin(th);t=np.asarray(t)[...,None];w0=np.where(s>1e-5,np.sin((1-t)*th)/np.maximum(s,1e-9),1-t);w1=np.where(s>1e-5,np.sin(t*th)/np.maximum(s,1e-9),t);q=a*w0+b*w1;return q/np.linalg.norm(q,axis=-1,keepdims=True)
def mat(q):
    x,y,z,w=np.moveaxis(q,-1,0);return np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],-1).reshape(q.shape[:-1]+(3,3))
def load(f,sk):
    b=Bvh(C+f+'.bvh');G,r,k=retarget(b,S[sk]['piv']);return G,r,1/120.
def gait(f,sk,N=24,want=None,lo=None,hi=None):
    G,r,dt=load(f,sk);piv=S[sk]['piv'];P=fk(G,r,piv);v=np.gradient(gaussian_filter1d(r[:,[0,2]],40,axis=0,mode='nearest'),axis=0)/dt;sp=np.linalg.norm(v,axis=1);hd=np.arctan2(v[:,0],v[:,1])
    e=np.stack([np.sin(hd),np.cos(hd)],1);a=((P[:,ID['foot_l']]-P[:,ID['foot_r']])[:,[0,2]]*e).sum(1);a=gaussian_filter1d(a,6);best=None;Q=quat(G);pairs=[]
    for g_ in(a,-a,np.gradient(a),-np.gradient(a)):
        pk=[i for i in range(8,len(g_)-8) if g_[i]==g_[i-8:i+9].max() and g_[i]>.35*g_.max()];pairs+=list(zip(pk[:-1],pk[1:]))
    for i,j in pairs:
        if (lo and i*dt<lo) or (hi and j*dt>hi):continue
        T=(j-i)*dt;dh=abs((hd[j]-hd[i]+np.pi)%(2*np.pi)-np.pi);h=np.arctan2(*(r[j]-r[i])[[0,2]]);R=rotY(-h);q0=quat(R@G[i]);q1=quat(R@G[j]);er=np.arccos(np.clip(np.abs((q0*q1).sum(-1)),0,1)).mean()+dh+.25*abs(sp[i]-sp[j])/max(.2,sp[i:j].mean())
        d=np.linalg.norm((r[j]-r[i])[[0,2]]);
        if best is None or er<best[0]:best=(er,i,j,h,d,T)
    er,i,j,h,d,T=best;R=rotY(-h);x=np.linspace(0,j-i,N,endpoint=False);k=np.floor(x).astype(int);t=x-k;g=lambda n:quat(R@G[n]);q=slerp(g(i+k),g(np.minimum(i+k+1,len(G)-1)),np.repeat(t[:,None],len(NM),1));rr=(r[i+k]*(1-t)[:,None]+r[i+k+1]*t[:,None])@R.T;u=np.linspace(0,1,N,endpoint=False)
    # замыкаем: разницу конца и начала раскладываем по всему кругу
    e0,e1=g(np.array([i]))[0],g(np.array([j]))[0]
    for n in range(N):
        dq=mat(e0)@np.swapaxes(mat(e1),-1,-2);full=quat(dq);one=np.zeros_like(full);one[:,3]=1;q[n]=quat(mat(slerp(one,full,np.full(len(NM),u[n])))@mat(q[n]))
    r0,r1=r[i]@R.T,r[j]@R.T;rr=rr-r0;rr[:,2]-=(r1-r0)[2]*u;rr[:,0]-=(r1-r0)[0]*u;rr[:,1]-=(r1-r0)[1]*u;rr[:,1]+=r[i,1];rr[:,0]-=rr[:,0].mean();rr[:,2]-=rr[:,2].mean();print(f'{f}: круг {T:.2f} с, путь {d:.2f} м, скорость {d/T:.2f}, ошибка {er:.3f}');return dict(G=mat(q),r=rr,T=T,d=d,sk=sk,f=f)
def still(f,sk,lo=6,hi=11,fps=10,avoid=(),face=True,maxstep=.12,t0=None):
    # стоянка: кусок, где конец похож на начало, а ступни не ходят
    G,r,dt=load(f,sk);piv=S[sk]['piv'];s=12;Gs=G[::s];rs=r[::s];P=fk(Gs,rs,piv);Q=quat(Gs);n=len(Gs);best=None;ft=P[:,[ID['foot_l'],ID['foot_r']]][:,:,[0,2]]
    for i in range(0,n-int(lo*10)):
        if t0 is not None and abs(i/10-t0)>1.5:continue
        if any(a<i/10+lo and i/10<b for a,b in avoid):continue
        for j in range(i+int(lo*10),min(n,i+int(hi*10)),2):
            er=np.arccos(np.clip(np.abs((Q[i]*Q[j]).sum(-1)),0,1)).mean();st=np.linalg.norm(ft[i:j]-np.median(ft[i:j],0),axis=2).max();mv=np.abs(np.diff(P[i:j,[ID['hand_l'],ID['hand_r'],ID['head']]],axis=0)).sum()/(j-i)
            c=er*2+max(0,st-maxstep)*3+.0*mv+np.linalg.norm(rs[i]-rs[j])
            if best is None or c<best[0]:best=(c,i,j,st)
    c,i,j,st=best;m=np.arange(i,j);T=(j-i)/10;q=Q[m].copy();rr=rs[m].copy();u=np.linspace(0,1,j-i,endpoint=False);w=np.clip((u-.72)/.28,0,1);w=w*w*(3-2*w)
    # последние доли круга плавно вливаются в начало
    e0,e1=Q[i],Q[j]
    dq=mat(e0)@np.swapaxes(mat(e1),-1,-2);full=quat(dq);one=np.zeros_like(full);one[:,3]=1
    for a in range(len(m)):q[a]=quat(mat(slerp(one,full,np.full(len(NM),w[a])))@mat(q[a]));rr[a]+=(rs[i]-rs[j])*w[a]
    # лицом вперёд: по ступням и тазу
    fw=mat(q)[:,ID['pelvis']][:,:,2].mean(0);h=np.arctan2(fw[0],fw[2]);R=rotY(-h);q=quat(R@mat(q));rr=rr@R.T;rr[:,[0,2]]-=np.median(rr[:,[0,2]],0);print(f'{f}: стоянка {i/10:.1f}–{j/10:.1f} с, ошибка {c:.3f}, ступни {st:.2f} м');return dict(G=mat(q),r=rr,T=T,d=0,sk=sk,f=f)
def sticks(c,n=8,w=150,h=300,az=(0,90)):
    piv=S[c['sk']]['piv'];P=fk(c['G'],c['r'],piv);I=np.full((h*len(az),w*n,3),235,np.uint8);col={'l':(200,90,30),'r':(30,60,210)}
    for a,z in enumerate(az):
        R=rotY(-np.radians(z))
        for k in range(n):
            p=P[int(k*len(P)/n)]@R.T;X=(w*k+w/2+p[:,0]*h/2.05).astype(int);Y=(h*(a+1)-12-p[:,1]*h/2.05).astype(int)
            for i,q in enumerate(PA):
                if q>=0:cv2.line(I,(X[q],Y[q]),(X[i],Y[i]),col.get(NM[i][-1] if NM[i][-2:] in('_l','_r') else '',(40,40,40)),2,cv2.LINE_AA)
            cv2.circle(I,(X[4],Y[4]-int(.09*h/2.05)),int(.1*h/2.05),(60,60,60),1,cv2.LINE_AA);cv2.line(I,(w*k,h*(a+1)-12),(w*k+w,h*(a+1)-12),(170,170,170),1)
    cv2.putText(I,f"{c['f']} T={c['T']:.2f} v={c['d']/c['T']:.2f}",(5,14),0,.45,(0,0,0),1);return I
if __name__=='__main__':
    L=[gait('035/35_01','m'),gait('007/07_01','m'),gait('137/137_24','f'),gait('142/142_07','m'),gait('137/137_33','m'),gait('142/142_01','k'),gait('142/142_08','k'),gait('016/16_35','k'),gait('009/09_01','m'),gait('137/137_42','m')]
    cv2.imwrite('/tmp/kl1.jpg',np.vstack([np.hstack([sticks(L[i]),sticks(L[i+1])]) for i in range(0,10,2)]))
