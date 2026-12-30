# собаки и кошки: волкодав из 0 A.D. → төбет и тазы (доли тела меняются на лету), львица → кошка. Метры, голова к +z
import sys;sys.path[:0]=['/home/claude/mal/py','/home/claude/folk/bpy']
from geo import *
W_='';D=['wolfhound','spine1','spine2','Neck1','Neck2','Neck3','Head','Jaw2']+[x+'_'+s for s in 'LR' for x in('FrontShoulder','FrontLeg1','FrontLeg2','FrontLeg3','FrontToe')]+['chest','belly']+[x+'_'+s for s in 'LR' for x in('BackLeg1','BackLeg2','BackLeg3','BackToe')]+['Tail1','Tail2','Tail3','Tail4','Tail5','ear1_L','ear1_R']
DM={'Jaw1':'Head','tongue1':'Jaw2','tongue2':'Jaw2','ear2_L':'ear1_L','ear2_R':'ear1_R','*':'spine2'}
def dog():return Rig('meshes/skeletal/wolfhound.dae',D,DM,.355,'wolfhound')
B='Horse_';CN=['Pelvis','Spine','Spine1','Neck','Neck1','Head']+[s+'_'+x for s in 'LR' for x in('Clavicle','UpperArm','Forearm','Hand','Finger0')]+[s+'_'+x for s in 'LR' for x in('Thigh','Calf','Foot','Toe0')]+['Tail','Tail1']
CATN=[B+n+'-node' for n in CN];CATM={'Horse-node':B+'Pelvis-node','*':B+'Spine1-node'}
def cat():return Rig('meshes/skeletal/animal_lioness.dae',CATN,CATM,.110,B+'Pelvis-node')
# движения собаки: волк той же породы скелета — его шаг ложится по именам
WOLF={'Bone':'wolfhound','Bone_005':'spine1','Bone_001':'spine2'}
def soles(r,names):
    """низ лапы у каждой ноги: точка подошвы в покое"""
    m=r.soup()[0];P=m['P'];out=[]
    for n in names:
        i=r.id[n];w=np.array([sum(x for j,x in W if j==i) for W in m['W']]);q=P[w>.5];q=q if len(q) else P[np.argsort(((P-r.pivot[i])**2).sum(1))[:4]];out.append((n,np.array([q[:,0].mean(),q[:,1].min(),q[:,2].mean()])))
    return out
def feet(r,q,t,S):
    G,O,_=r.fk(q,t);return np.array([O[r.id[n]]+G[r.id[n]]@(p-r.pivot[r.id[n]]) for n,p in S])
def level(r,c,S,body=None):
    """ни одна точка не ниже земли, хотя бы одна касается"""
    R=[];m=r.soup()[0]
    for q,t in zip(c['Q'],c['R']):
        X=r.skin(m,q,t);R.append([0*t[0],t[1]-X[:,1].min(),t[2]])
    R=np.array(R);R[:,2]-=R[0,2];c['R']=R;return c
def retarget(r,src,names,f,n,k,a=0.,b=1.,loop=True):
    """чужое движение на наш скелет: поворот каждой кости относительно покоя своего зверя"""
    e=Dae('animation/quadraped/'+f+'.dae');T=e.clip();ts=next(iter(T.values()))[0];t0,t1=ts[0]+(ts[-1]-ts[0])*a,ts[0]+(ts[-1]-ts[0])*b;times=np.linspace(t0,t1,n+1)[:-1] if loop else np.linspace(t0,t1,n);sk=src.skin();inv={j:sk['inv'][i] for i,j in enumerate(sk['J'])};back={v:u for u,v in names.items()};Q=[];R=[]
    for t in times:
        W=e.pose(T,t);G=[];q=[]
        for i,nm in enumerate(r.names):
            s=back.get(nm,nm);p=r.parent[i]
            if s in inv and s in e.byname:A3=ortho(C@(W[e.byname[s]]@inv[s])[:3,:3]@C.T)
            else:A3=G[p] if p>=0 else np.eye(3)
            G.append(A3);q.append(m2q(A3 if p<0 else G[p].T@A3))
        s=back.get(r.names[0],r.names[0]);pv=np.linalg.inv(inv[s])[:3,3];A=W[e.byname[s]]@inv[s];R.append(C@((A@np.r_[pv,1])[:3]-pv)*k);Q.append(q)
    Q=np.array(Q)
    for i in range(1,len(Q)):
        m=(Q[i]*Q[i-1]).sum(-1)<0;Q[i][m]*=-1
    return dict(Q=Q,R=np.array(R),T=float(t1-t0))
def dog_clips(r):
    S=soles(r,['FrontToe_L','FrontToe_R','BackToe_L','BackToe_R']);wolf=Dae('meshes/skeletal/wolf.dae');A='animation/quadraped/wolfhound_';o={}
    def take(f,n,a,b,loop=False):
        e=Dae(A+f+'.dae');ts=next(iter(e.clip().values()))[0];L=ts[-1]-ts[0];t=np.linspace(ts[0]+a,ts[0]+b,n+1)[:-1] if loop else np.linspace(ts[0]+a,ts[0]+b,n);c=r.clip(A+f+'.dae',times=t);c['T']=float(b-a);return c
    e=Dae(A+'walk.dae');L=(lambda t:t[-1]-t[0])(next(iter(e.clip().values()))[0]);o['run']=take('walk',14,0,L,True);o['walk']=retarget(r,wolf,WOLF,'wolf_walk',14,.355);o['stand']=take('idle_long',1,0,0);o['sit']=take('idle_sit',7,0,1.35);o['lie']=take('idle_laydown',12,0,3.6);o['sniff']=take('idle1',14,.35,4.6)
    for k,c in o.items():level(r,c,S)
    return o,S
def cat_clips(r):
    S=soles(r,[B+x+'-node' for x in('L_Finger0','R_Finger0','L_Toe0','R_Toe0')]);A='animation/quadraped/lion_';o={}
    for k,f,n in(('walk','walk',14),('run','run',12)):o[k]=r.clip(A+f+'.dae',n=n)
    o['stand']=r.clip(A+'idle_01.dae',times=[0.]);dg=dog();src=Dae('meshes/skeletal/wolfhound.dae');M={'wolfhound':'Pelvis','spine1':'Spine','spine2':'Spine1','Neck1':'Neck','Neck2':'Neck1','Head':'Head','Tail1':'Tail','Tail3':'Tail1'}
    for s in 'LR':M.update({'FrontShoulder_'+s:s+'_Clavicle','FrontLeg1_'+s:s+'_UpperArm','FrontLeg2_'+s:s+'_Forearm','FrontLeg3_'+s:s+'_Hand','FrontToe_'+s:s+'_Finger0','BackLeg1_'+s:s+'_Thigh','BackLeg2_'+s:s+'_Calf','BackLeg3_'+s:s+'_Foot','BackToe_'+s:s+'_Toe0'})
    M={k:B+v+'-node' for k,v in M.items()}
    for k,f,n,a,b in(('sit','wolfhound_idle_sit',6,0,1.35/9.58),('lie','wolfhound_idle_laydown',10,0,3.6/12.96)):o[k]=retarget(r,src,M,f,n,.110*1.1,a,b,False)
    for k,c in o.items():level(r,c,S)
    return o,S
def show(r,o,name,n=8,ey=(2.6,1.0,.4),at=(0,0,.38),scale=1.):
    from bl import scene,shot,cam;import bpy;from PIL import Image
    m=outward(pack(r.soup()[0]));rows=[]
    for k,c in o.items():
        ims=[]
        for i in np.linspace(0,len(c['Q'])-1,n).round().astype(int):
            P=r.skin(m,c['Q'][i],c['R'][i]);scene(300,260,5);me=bpy.data.meshes.new('b');me.from_pydata([(p[0]*scale,-p[2]*scale,p[1]*scale) for p in P],[],[tuple(int(x) for x in t) for t in m['T']]);q=bpy.data.objects.new('b',me);bpy.context.scene.collection.objects.link(q);g=bpy.data.meshes.new('g');g.from_pydata([(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[],[(0,1,2,3)]);q=bpy.data.objects.new('g',g);bpy.context.scene.collection.objects.link(q);cam((ey[0],-ey[2],ey[1]),at,50);f=f'/tmp/i{i}.png';shot(f);ims.append(Image.open(f).convert('RGB').copy())
        S=Image.new('RGB',(300*n,260));[S.paste(x,(j*300,0)) for j,x in enumerate(ims)];rows.append(S)
    S=Image.new('RGB',(300*n,260*len(rows)));[S.paste(x,(0,i*260)) for i,x in enumerate(rows)];S.save(f'/home/claude/mal/pre/{name}.jpg',quality=86);print(name,S.size,list(o))
if __name__=='__main__':
    r=dog();o,S=dog_clips(r);print('собака: кости',len(r.names),'родители',r.parent,'подошвы',[(n,p.round(3).tolist()) for n,p in S]);show(r,o,'it_dog')
    c=cat();o,S=cat_clips(c);print('кошка: кости',len(c.names),'подошвы',[(n,p.round(3).tolist()) for n,p in S]);show(c,o,'it_cat',scale=2.6)
