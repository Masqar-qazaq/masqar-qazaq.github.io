# скелет 0 A.D. → простой вид: у каждой кости точка вращения и родитель, оси всех костей в покое совпадают с осями зверя
# (x — вбок, y — вверх, z — вперёд, к голове; метры). Кадр движения — поворот каждой кости относительно родителя и сдвиг корня
import numpy as np,sys
sys.path.insert(0,'/home/claude/mal/py')
from dae import *
C=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
def m2q(R):
    m=R;t=np.trace(m)
    if t>0:s=np.sqrt(t+1)*2;q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(m)));j=(i+1)%3;k=(i+2)%3;s=np.sqrt(1+m[i,i]-m[j,j]-m[k,k])*2;q=[0]*4;q[i]=s/4;q[j]=(m[j,i]+m[i,j])/s;q[k]=(m[k,i]+m[i,k])/s;q[3]=(m[k,j]-m[j,k])/s
    q=np.array(q);return q/np.linalg.norm(q)
def q2m(q):
    x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def qm(a,b):
    ax,ay,az,aw=a;bx,by,bz,bw=b;return np.array([aw*bx+ax*bw+ay*bz-az*by,aw*by-ax*bz+ay*bw+az*bx,aw*bz+ax*by-ay*bx+az*bw,aw*bw-ax*bx-ay*by-az*bz])
def rx(a):return np.array([np.sin(a/2),0,0,np.cos(a/2)])
def ry(a):return np.array([0,np.sin(a/2),0,np.cos(a/2)])
def rz(a):return np.array([0,0,np.sin(a/2),np.cos(a/2)])
def ortho(M):
    U,_,V=np.linalg.svd(M);return U@V
class Rig:
    """names,parent,pivot(в метрах); mesh: P,UV,tri,bi,bw,mat"""
    def __init__(s,file,keep,merge,k,root):
        s.k=k;s.d=d=Dae(file);s.sk=sk=d.skin();J=sk['J'];s.names=keep;s.id={n:i for i,n in enumerate(keep)};s.merge=merge;s.root=root
        s.bind={j:np.linalg.inv(sk['inv'][i]) for i,j in enumerate(J)};s.inv={j:sk['inv'][i] for i,j in enumerate(J)}
        s.pivot=np.array([C@s.bind[n][:3,3]*k for n in keep]);s.parent=[]
        for n in keep:
            p=d.nodes[d.byname[n]]['parent']
            while p is not None and s.to(d.nodes[p]['name']) is None:p=d.nodes[p]['parent']
            q=s.to(d.nodes[p]['name']) if p is not None else None
            while q==n:
                p=d.nodes[p]['parent'];q=s.to(d.nodes[p]['name']) if p is not None else None
            s.parent.append(s.id[q] if q in s.id else -1)
    def to(s,n):
        n=s.merge.get(n,n);return n if n in s.id else None
    def soup(s,file=None,mat=0):
        """сетка с весами: точки, развёртка, треугольники"""
        d=s.d if file is None else Dae(file);sk=d.skin();out=[]
        for m in d.mesh():
            B=sk['B'];P=(np.c_[m['P'],np.ones(len(m['P']))]@B.T)[:,:3]@C.T*s.k;W=[]
            for l in sk['L']:
                w={}
                for j,x in l:
                    n=s.to(sk['J'][j])
                    if n is None:n=s.merge['*']
                    w[s.id[n]]=w.get(s.id[n],0)+x
                w=sorted(w.items(),key=lambda q:-q[1])[:4];t=sum(x for _,x in w) or 1;W.append([(j,x/t) for j,x in w])
            key={};V=[];T=[]
            for a,b in zip(m['vi'],m['ti']):
                t=[]
                for v,u in zip(a,b):
                    q=(int(v),tuple(np.round(m['UV'][u],4)))
                    if q not in key:key[q]=len(V);V.append(q)
                    t.append(key[q])
                if len(set(t))==3:T.append(t)
            vi=[v for v,_ in V];out.append(dict(P=P[vi],UV=np.array([u for _,u in V]),T=np.array(T),W=[W[v] for v in vi],vi=np.array(vi),mat=mat))
        return out
    def clip(s,file,times=None,n=None):
        e=Dae(file);T=e.clip();ts=next(iter(T.values()))[0];t0,t1=ts[0],ts[-1]
        if times is None:times=np.linspace(t0,t1,n+1)[:-1] if n else ts[:-1]
        Q=[];R=[]
        for t in times:
            W=e.pose(T,t);G=[];q=[]
            for i,n_ in enumerate(s.names):
                A=W[e.byname[n_]]@s.inv[n_];A3=ortho(C@A[:3,:3]@C.T);G.append(A3);p=s.parent[i];q.append(m2q(A3 if p<0 else G[p].T@A3))
            h=s.names[0];A=W[e.byname[h]]@s.inv[h];pv=s.bind[h][:3,3];R.append(C@((A@np.r_[pv,1])[:3]-pv)*s.k);Q.append(q)
        Q=np.array(Q)
        for f in range(1,len(Q)):
            m=(Q[f]*Q[f-1]).sum(-1)<0;Q[f][m]*=-1
        return dict(Q=Q,R=np.array(R),T=float(t1-t0),t=np.array(times)-t0)
    def fk(s,q,r,scale=None):
        """матрицы костей 3×4 (в метрах) для поворотов q и сдвига корня r; scale — на сколько растянута каждая кость"""
        n=len(s.names);S=np.ones((n,3)) if scale is None else scale;G=[None]*n;O=np.zeros((n,3));pv=np.zeros((n,3))
        for i in range(n):
            p=s.parent[i];R=q2m(q[i])
            if p<0:pv[i]=s.pivot[i];G[i]=R;O[i]=pv[i]+r
            else:off=S[p]*(s.pivot[i]-s.pivot[p]);G[i]=G[p]@R;O[i]=O[p]+G[p]@off
        return G,O,S
    def skin(s,m,q,r,scale=None):
        G,O,S=s.fk(q,r,scale);out=np.zeros_like(m['P'])
        for v,(p,w) in enumerate(zip(m['P'],m['W'])):
            for j,x in w:out[v]+=x*(O[j]+G[j]@(S[j]*(p-s.pivot[j])))
        return out
H='Horse_'
PONY=[H+n for n in ['Spine','Spine_1','Spine_2','Neck','Neck_1','Neck_2','Head','ear_R','ear_L','shoulder_R','upperarm_R','Arm_R','Forearm_R','Hand_R','Hoof_R','shoulder_L','upperarm_L','Arm_L','Forearm_L','Hand_L','Hoof_L','Belly','Thigh_L','Leg_L','Shin_L','Foot_L','Hoof_back_L','Thigh_R','Leg_R','Shin_R','Foot_R','Hoof_back_R','Tail','Tail_3','Tail_5','Tail_7','Tail_9']]
PONYM={H+'ear_2_R':H+'ear_R',H+'ear_2_L':H+'ear_L',H+'Femur_L':H+'Spine',H+'Femur_R':H+'Spine',H+'Tail_base':H+'Tail',H+'Tail_2':H+'Tail',H+'Tail_4':H+'Tail_3',H+'Tail_6':H+'Tail_5',H+'Tail_8':H+'Tail_7',H+'Tail_10':H+'Tail_9',H+'root':H+'Spine','*':H+'Neck_1'}
def pony():return Rig('meshes/skeletal/pony.dae',PONY,PONYM,.452,H+'Spine')
K='Camelus_'
CAMEL=[K+n for n in ['Pelvis','Spine','Spine1','Spine2','Neck_01','Neck_03','Neck_04','Head','Bot_Jaw_1','shoulder_R','upperarm_R','Arm_R','Forearm_R','Hand_R','Hoof_R','shoulder_L','upperarm_L','Arm_L','Forearm_L','Hand_L','Hoof_L','Belly','Tail','Tail_02','Thigh_R','Leg_R','Foreleg_R','Shin_R','Foot_R','Hoof_back_R','Thigh_L','Leg_L','Foreleg_L','Shin_L','Foot_L','Hoof_back_L']]
CAMELM={K+'Neck_02':K+'Neck_01',K+'Bot_Jaw_2':K+'Bot_Jaw_1',K+'Top_Jaw':K+'Head',K+'Top_Jaw_R':K+'Head',K+'Top_Jaw_L':K+'Head',K+'Tail_01':K+'Tail',K+'Tail_03':K+'Tail_02',K+'Femur_R':K+'Pelvis',K+'Femur_L':K+'Pelvis',K+'Tail_Root':K+'Pelvis',K+'Rein':K+'Head',K+'root':K+'Pelvis','*':K+'Pelvis'}
def camel(k=.352):return Rig('meshes/skeletal/camel.dae',CAMEL,CAMELM,k,K+'Pelvis')
if __name__=='__main__':
    for nm,r,cl in(('pony',pony(),['pony_walk','pony_trot','pony_gallop','pony_idle_a','pony_idle_c']),('camel',camel(),['camel_walk','camel_idle_01','camel_idle_04','camel_sit'])):
        m=r.soup()[0];print(nm,'точек',len(m['P']),'треугольников',len(m['T']),'костей',len(r.names),'родители',r.parent);print('  рост',m['P'].min(0).round(2),m['P'].max(0).round(2))
        for c in cl:
            f=f'animation/quadraped/{c}.dae';e=Dae(f);T=e.clip();ts=next(iter(T.values()))[0];q=r.clip(f,times=[ts[len(ts)//3]]);W=e.pose(T,ts[len(ts)//3]);d=r.d
            ref=(skinned(d.mesh()[0],d.skin(),W,e)@C.T*r.k)[m['vi']];mine=r.skin(m,q['Q'][0],q['R'][0]);er=np.linalg.norm(ref-mine,axis=1);print('  ',c,'расхождение, см: среднее',(er.mean()*100).round(2),'наибольшее',(er.max()*100).round(2),'у точки',m['P'][er.argmax()].round(2))
