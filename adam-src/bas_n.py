# голова малыша: та же сетка, что у всех голов, форма младенца. Ничей портрет: формы MakeHuman (CC0) и общие приметы казахского лица из better.py
src_=open('/home/claude/adam/bas_a.py',encoding='utf8').read();exec(src_[:src_.index("bpy.ops.wm.read_factory_settings")])
from better import baby
from tik_n import TEL
import pickle,os
P_=dict(sabi=(baby('male',.06,cheek__cheek_volume_incr=.12,cheek__cheek_bones_incr=.10,head__head_round=.15,eyes__eye_epicanthus_in=.45,eyes__eye_eyefold_down=.30,eyes__eye_scale_incr=.34,eyes__eye_corner2_up=.10,nose__nose_scale_depth_decr=.20,nose__nose_scale_horiz_incr=.15,nose__nose_point_up=.25,mouth__mouth_angles_up=.30,mouth__mouth_upperlip_volume_incr=.25,mouth__mouth_lowerlip_volume_incr=.20),'young_asian_male',1))
bpy.ops.wm.read_factory_settings(use_empty=True);D=pickle.load(open('bas_a.pkl','rb'));KH=1.10
from kor import Proxy
for n,(p,sk,br) in P_.items():
    S=TEL();HS,_=heads(S);V=shape(p);V=V*(S[ids('body')][:,1].max()/V[ids('body')][:,1].max());H,_=heads(V);V=(V-H['head'])*KH+HS['head'];v,u,g,nn=subdiv(V);ey={}
    for c in'lr':
        b=V[ids(f'helper-{c}-eye')];ey[c]=dict(c=(b.max(0)+b.min(0))/2,r=float((b.max(0)-b.min(0))[0]/2),l1=V[ids(f'helper-{c}-eyelashes-1')],l2=V[ids(f'helper-{c}-eyelashes-2')])
    q=Proxy(A+f'eyebrows/eyebrow{br:03d}/eyebrow{br:03d}.mhclo');D['H'][n]=dict(sex='n',V=v,N=nn,eye=ey,brow=dict(V=q.fit(V),F=q.F,uv=q.uv,FU=q.FU,n=br),skin=sk,neck=HS['neck_01'],head=HS['head'],top=v[:,1].max());print(n,len(v),'верх',round(float(v[:,1].max()),3),'глаз',ey['l']['c'].round(3),round(ey['l']['r'],4))
pickle.dump(D,open('bas_a.pkl.tmp','wb'));os.replace('bas_a.pkl.tmp','bas_a.pkl')
