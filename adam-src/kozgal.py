# движения живых людей: записи mocap.cs.cmu.edu (свободны, NSF EIA-0196217) перекладываем на наш скелет
import sys;sys.path.insert(0,'/home/claude/adam')
import numpy as np,pickle
C='/home/claude/ext/cmu/repo/data/'
def euler(ax,a):
    c,s=np.cos(a),np.sin(a);o=np.zeros_like(a);i=np.ones_like(a)
    m={'X':[i,o,o,o,c,-s,o,s,c],'Y':[c,o,s,o,i,o,-s,o,c],'Z':[c,-s,o,s,c,o,o,o,i]}[ax];return np.stack(m,-1).reshape(a.shape+(3,3))
class Bvh:
    def __init__(s,path):
        L=open(path).read().split('\n');s.n=[];s.par=[];s.off=[];s.ch=[];st=[];i=0;end=False
        while not L[i].startswith('MOTION'):
            p=L[i].split();i+=1
            if not p:continue
            if p[0] in('ROOT','JOINT'):s.n.append(p[1]);s.par.append(st[-1] if st else -1);cur=len(s.n)-1;end=False
            elif p[0]=='End':end=True
            elif p[0]=='{':st.append(cur if not end else -9)
            elif p[0]=='}':st.pop();end=False
            elif p[0]=='OFFSET' and not end:s.off.append([float(x) for x in p[1:4]])
            elif p[0]=='CHANNELS':s.ch.append(p[2:])
        nf=int(L[i+1].split()[1]);s.dt=float(L[i+2].split()[2]);D=np.array([[float(x) for x in l.split()] for l in L[i+3:i+3+nf] if l.strip()]);s.F=len(D);k=0;s.R=[None]*len(s.n);s.off=np.array(s.off);s.id={n:i for i,n in enumerate(s.n)};loc=[]
        for j,c in enumerate(s.ch):
            q=np.tile(np.eye(3),(s.F,1,1));t=np.tile(s.off[j],(s.F,1)) if j else np.zeros((s.F,3))
            for x in c:
                v=D[:,k];k+=1
                if x.endswith('position'):t[:,'XYZ'.index(x[0])]=v
                else:q=q@euler(x[0],np.radians(v))
            loc.append((q,t))
        s.G=np.zeros((len(s.n),s.F,3,3));s.P=np.zeros((len(s.n),s.F,3))
        for j,p in enumerate(s.par):
            q,t=loc[j]
            if p<0:s.G[j]=q;s.P[j]=t
            else:s.G[j]=s.G[p]@q;s.P[j]=s.P[p]+np.einsum('fij,fj->fi',s.G[p],t)
# наш скелет: имя, родитель, кость-источник, следующая точка (для направления)
BON=[('pelvis',None,'Hips'),('spine1','pelvis','LowerBack'),('spine2','spine1','Spine1'),('neck','spine2','Neck1'),('head','neck','Head'),
 ('clav_l','spine2','LeftShoulder'),('uarm_l','clav_l','LeftArm'),('larm_l','uarm_l','LeftForeArm'),('hand_l','larm_l','LeftHand'),('fa_l','hand_l',None),('fb_l','fa_l',None),('th_l','hand_l',None),
 ('clav_r','spine2','RightShoulder'),('uarm_r','clav_r','RightArm'),('larm_r','uarm_r','RightForeArm'),('hand_r','larm_r','RightHand'),('fa_r','hand_r',None),('fb_r','fa_r',None),('th_r','hand_r',None),
 ('thigh_l','pelvis','LeftUpLeg'),('calf_l','thigh_l','LeftLeg'),('foot_l','calf_l','LeftFoot'),('toe_l','foot_l',None),('thigh_r','pelvis','RightUpLeg'),('calf_r','thigh_r','RightLeg'),('foot_r','calf_r','RightFoot'),('toe_r','foot_r',None)]
NM=[b[0] for b in BON];ID={n:i for i,n in enumerate(NM)};PA=[ID[b[1]] if b[1] else -1 for b in BON]
MH=dict(pelvis='pelvis',spine1='spine_01',spine2='spine_03',neck='neck_01',head='head',clav='clavicle',uarm='upperarm',larm='lowerarm',hand='hand',fa='middle_01',fb='middle_02',th='thumb_01',thigh='thigh',calf='calf',foot='foot',toe='ball')
def between(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);s=np.linalg.norm(v);c=a@b
    if s<1e-8:return np.eye(3)
    v/=s;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+s*K+(1-c)*K@K
CH={'uarm':('larm','LeftArm','LeftForeArm'),'larm':('hand','LeftForeArm','LeftHand'),'thigh':('calf','LeftUpLeg','LeftLeg'),'calf':('foot','LeftLeg','LeftFoot')}
def retarget(b,piv,frames=None):
    """полные повороты наших костей относительно позы покоя и путь таза, метры"""
    f=np.arange(1,b.F) if frames is None else frames;n=len(BON);G=np.zeros((len(f),n,3,3));mir=lambda s,k:s if k=='l' else s.replace('Left','Right')
    for i,(nm,p,src) in enumerate(BON):
        base=nm[:-2] if nm[-2:] in('_l','_r') else nm;sd=nm[-1]
        if src is None:G[:,i]=G[:,PA[i]];continue
        j=b.id[src];D=b.G[j][f]@b.G[j][0].T;A=np.eye(3)
        if base in CH:
            c,s0,s1=CH[base];t0=piv[ID[c+'_'+sd]]-piv[i];q0=b.P[b.id[mir(s1,sd)]][0]-b.P[b.id[mir(s0,sd)]][0];A=between(t0,q0)
        elif base=='hand':A=between(piv[ID['hand_'+sd]]-piv[ID['larm_'+sd]],b.P[b.id[mir('LeftHand',sd)]][0]-b.P[b.id[mir('LeftForeArm',sd)]][0])
        elif base=='clav':
            # ключица: наш покой — уже с опущенными руками, поэтому берём только её живое движение относительно груди
            C_=np.einsum('fji,fjk->fik',G[:,PA[i]],D);u,_,v=np.linalg.svd(C_.mean(0));G[:,i]=np.einsum('fij,fjk->fik',G[:,PA[i]],C_@(u@v).T);continue
        elif base=='foot':A=np.eye(3)
        G[:,i]=D@A
    leg=lambda P,a,c,d:np.linalg.norm(P[a]-P[c])+np.linalg.norm(P[c]-P[d])
    Ls=np.linalg.norm(b.P[b.id['LeftUpLeg']][0]-b.P[b.id['LeftLeg']][0])+np.linalg.norm(b.P[b.id['LeftLeg']][0]-b.P[b.id['LeftFoot']][0]);Lt=np.linalg.norm(piv[ID['thigh_l']]-piv[ID['calf_l']])+np.linalg.norm(piv[ID['calf_l']]-piv[ID['foot_l']]);k=Lt/Ls;return G,b.P[0][f]*k,k
def fk(G,root,piv):
    n=len(BON);P=np.zeros((len(G),n,3))
    for i,p in enumerate(PA):P[:,i]=root if p<0 else P[:,p]+np.einsum('fij,j->fi',G[:,p],piv[i]-piv[p])
    return P
def quat(R):
    # матрицы -> (x,y,z,w), w>=0
    m=R;t=np.trace(m,axis1=-2,axis2=-1);q=np.zeros(m.shape[:-2]+(4,));w=np.sqrt(np.maximum(0,1+t))/2;x=np.sqrt(np.maximum(0,1+m[...,0,0]-m[...,1,1]-m[...,2,2]))/2;y=np.sqrt(np.maximum(0,1-m[...,0,0]+m[...,1,1]-m[...,2,2]))/2;z=np.sqrt(np.maximum(0,1-m[...,0,0]-m[...,1,1]+m[...,2,2]))/2
    q[...,0]=np.copysign(x,m[...,2,1]-m[...,1,2]);q[...,1]=np.copysign(y,m[...,0,2]-m[...,2,0]);q[...,2]=np.copysign(z,m[...,1,0]-m[...,0,1]);q[...,3]=w;return q/np.linalg.norm(q,axis=-1,keepdims=True)
def local(G):
    L=G.copy()
    for i,p in enumerate(PA):
        if p>=0:L[:,i]=np.einsum('fji,fjk->fik',G[:,p],G[:,i])
    return L
