# малыш для otyr.js: скелет, оси кисти, голова, кисти со ступнями; одежда — f_sabi.py, тюбетейка — из bas_kiim
from vyvoz_ad import *
import pyfqmr
def axes_n():
    from tulga import heads;B=SK_['B']['n'];H,_=heads(B['V0']);M=B['M']['hand_l'];p=lambda n:(M@np.r_[H[n],1])[:3];w=p('hand_l');f=p('middle_01_l')-w;l=np.linalg.norm(f);f=f/l;t=p('index_01_l')-p('pinky_01_l');t=t-f*(t@f);t/=np.linalg.norm(t);n=np.cross(f,t);return dict(f=f.round(4).tolist(),t=t.round(4).tolist(),n=n.round(4).tolist(),l=round(float(l),4))
def foot(n):
    """босая ступня: сетка тела ниже щиколотки, кожа — с ладони той же картинки"""
    B=SK_['B']['n'];V,W=B['V'],B['W'];k=W[:,[ID['foot_l'],ID['toe_l']]].sum(1);F=[f for f in SK_['F'] if min(k[i] for i in f)>.10];u,i=np.unique(np.concatenate([np.ravel(f) for f in F]),return_inverse=True);r={int(a):b for b,a in enumerate(u)};T=np.array([t for f in F for t in((r[f[0]],r[f[1]],r[f[2]]),(r[f[0]],r[f[2]],r[f[3]]))]);P=V[u]
    m=pyfqmr.Simplify();m.setMesh(P*100,T.astype(np.int32));m.simplify_mesh(target_count=n,aggressiveness=4,preserve_border=n>200,verbose=False);v,f,_=m.getMesh();v=np.array(v)/100;f=np.array(f).astype(int);tr=Tree(P,T);_,i_,a,b=tr.near(v);w=tr.at(i_,a,b,W[u]);N=vnormals(v,f);lo,hi=v.min(0),v.max(0);q=(v-lo)/(hi-lo);return v,f,N,w,np.c_[.61+.11*q[:,0],.58+.13*q[:,2]]
def hands_n(lod):
    L=qol.lowhand((420,170)[lod]);U=qol.uv(L);B=SK_['B']['n'];v=qol.put(B['V'][qol.HV],L);N=vnormals(B['V'],tris([tuple(f) for f in SK_['F']]));n=qol.put(N[qol.HV],L);w=qol.put(B['W'][qol.HV],L);fv,ff,fn,fw,fu=foot((340,120)[lod]);V=np.vstack([v,fv]);N_=np.vstack([n,fn]);W=np.vstack([w,fw]);U=np.vstack([U,fu]);T=np.vstack([L[0],ff+len(v)]);m=np.array([-1,1,1.]);R=W.copy()
    for a in('hand','fa','fb','th','larm','foot','toe','calf'):R[:,ID[a+'_r']]=W[:,ID[a+'_l']];R[:,ID[a+'_l']]=0
    n=len(V);print('кисти и ступни',lod,2*n,2*len(T));return mesh(np.vstack([V,V*m]),np.vstack([U,U]),np.vstack([N_,N_*m]),np.vstack([W,R]),np.vstack([T,T[:,::-1]+n]),np.full(2*n,3))
def head_n(h='sabi'):
    P=[head_mesh(n,i)[1] for i,n in enumerate((2400,800))];q=[p(h) for p in P];return dict(P=[b64(pos(a)) for a,_ in q],N=[b64(nrm(b).T.copy()) for _,b in q],tex=webp(np.asarray(Image.open(f'/home/claude/adam/t_{h}.png')),f'h_{h}.webp',66),eye=np.round(np.r_[HH[h]['eye']['l']['c'],HH[h]['eye']['l']['r']],4).tolist(),top=round(float(HH[h]['top']),4),sk='n',lip=lip_(h))
def sabi(J):
    J['rig']=dict(n=np.round(SK_['B']['n']['piv'],4).ravel().tolist());J['hb']=dict(n=axes_n());J['head']=dict(sabi=head_n());J['hand']=dict(n=[hands_n(i) for i in(0,1)]);J['hat']['taqiya_sabi']=[hat(taqiya('sabi',l)) for l in(0,1)];return J
