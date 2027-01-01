# набор движений для сайта → clips.json
from klip import *;import json
from vyvoz_ad import clipq
def roll(c,sgn=1):
    # все шаги начинаем с одного места: левая ступня впереди дальше всего
    piv=S[c['sk']]['piv'];P=fk(c['G'],c['r'],piv);a=P[:,ID['foot_l'],2]-P[:,ID['foot_r'],2];k=int(np.argmax(a));return dict(c,G=np.roll(c['G'],-k,0),r=np.roll(c['r'],-k,0))
def level(c,want=-3.):
    # куда в среднем смотрит лицо: разницу с нужным наклоном делим между шеей и головой
    G=c['G'].copy();f=G[:,ID['head']][:,:,2].mean(0);p=np.degrees(np.arctan2(f[1],np.hypot(f[0],f[2])));d=np.radians(want-p);R=lambda a:np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]])
    G[:,ID['neck']]=R(d*.5)@G[:,ID['neck']];G[:,ID['head']]=R(d)@G[:,ID['head']];f2=G[:,ID['head']][:,:,2].mean(0);print('  взгляд',c['f'],round(p,1),'->',round(float(np.degrees(np.arctan2(f2[1],np.hypot(f2[0],f2[2])))),1));return dict(c,G=G)
def meanrot(R):
    u,_,v=np.linalg.svd(R.mean(0));d=np.diag([1,1,np.linalg.det(u@v)]);return u@d@v
def calm(c,want=-3.,amp=.6,chest=True):
    # стоит прямо: средний крен и поворот головы и груди убираем, сами движения головы чуть тише
    G=c['G'].copy();RX=lambda a:np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]]);one=np.array([0,0,0,1.])
    def fix(i,D,sub,amp):
        M=meanrot(G[:,i]);C=D@M.T;q=quat(np.einsum('ij,fjk->fik',D@M.T,G[:,i])@D.T);q=np.where(q[:,3:]<0,-q,q);dev=mat(slerp(np.tile(one,(len(q),1)),q,np.full(len(q),amp)));return np.einsum('fij,jk->fik',dev,D)
    s2=ID['spine2'];f=meanrot(G[:,s2])[:,2];p=np.arctan2(f[1],np.hypot(f[0],f[2]))
    if chest:
        old=G[:,s2].copy();new=fix(s2,RX(p*.6),None,1.);K=new@np.swapaxes(old,-1,-2)
        for n in NM:
            if n in('pelvis','spine1') or n.startswith(('thigh','calf','foot','toe')):continue
            G[:,ID[n]]=K@G[:,ID[n]]
    G[:,ID['neck']]=fix(ID['neck'],RX(np.radians(want*.4-6)),None,amp);G[:,ID['head']]=fix(ID['head'],RX(np.radians(want)),None,amp);return dict(c,G=G)
W=dict(walk=gait('035/35_01','m'),walkf=gait('113/113_25','f'),walko=gait('142/142_07','m'),walks=gait('008/08_04','m'),walkk=gait('142/142_08','k'),runk=gait('016/16_35','k',20),run=gait('009/09_01','k',20))
W={k:calm(c,-9. if k=='walko' else -4.,.8,False) for k,c in W.items()};out={k:clipq(roll(c)) for k,c in W.items()}
I=dict(idle=still('077/77_02','m',lo=4,hi=7.5,fps=10),idlef=still('113/113_21','f'),idleo=still('137/137_32','m'),talk=still('018/18_08','m',maxstep=.2),talk2=still('019/19_08','m',maxstep=.2),idlek=still('137/137_19','k'))
I={k:calm(c,-9. if k=='idleo' else -4.,.75 if k.startswith('talk') else .6,not k.startswith('talk')) for k,c in I.items()}
for k,c in I.items():out[k]=clipq(c)
json.dump(out,open('/home/claude/adam/clips.json','w'),separators=(',',':'));print('движения',len(json.dumps(out))//1024,'КБ')
A=[roll(c) for c in W.values()]+list(I.values());A+=[A[-1]]*(len(A)%2);cv2.imwrite('/tmp/kl3.jpg',np.vstack([np.hstack([sticks(A[i]),sticks(A[i+1])]) for i in range(0,len(A),2)]))
