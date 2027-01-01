# люди → adam.json: скелеты, движения, тела, головы, руки, уборы, картинки
from shashy import crown,uki
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
import json,base64,gzip,os,pickle,io
from teri import *;from bas_kiim import *;from kozgal import NM,PA,ID,quat,local
from PIL import Image
OUT='/home/claude/adam/out/';os.makedirs(OUT,exist_ok=True);SK_=pickle.load(open('/home/claude/adam/suyek.pkl','rb'));NB=len(NM)
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def top4(W):
    o=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,o,1);w=w/np.maximum(w.sum(1),1e-9)[:,None];w[w<.02]=0;w/=w.sum(1)[:,None];x=np.floor(w*255+.5).astype(int);x[:,0]+=255-x.sum(1);return o.astype(np.uint8),x.astype(np.uint8)
def u8(x):return np.round(np.clip(x,0,1)*255).astype(np.uint8)
def nrm(N):return np.round((N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]+1)*127.5).astype(np.uint8)
def pos(P):return np.round(P*8000).astype('<i2').T.copy()
def mesh(P,U,N,W,T,mat,ao=None,flex=None):
    n=len(P);assert n<65536;o,w=top4(W);E=np.c_[u8(np.ones(n) if ao is None else ao),u8(np.zeros(n) if flex is None else flex),np.asarray(mat).astype(np.uint8),np.zeros(n,np.uint8)];return dict(n=n,P=b64(pos(P)),U=b64(np.round(np.clip(U,0,1)*65535).astype('<u2').T.copy()),N=b64(nrm(N).T.copy()),B=b64(o.T.copy()),W=b64(w.T.copy()),E=b64(E.T.copy()),I=b64(T.astype('<u2')))
def webp(im,f,q,mode=None):
    Image.fromarray(im,mode).save(OUT+f,'WEBP',quality=q,method=6);return base64.b64encode(open(OUT+f,'rb').read()).decode()
def etek(name,d):
    # где покоятся цепочки подола: радиусы полотна на трёх высотах
    c=pickle.load(open(f"/home/claude/adam/tk_{d.get('cloth',name)}.pkl",'rb'));V=c['V'];k=SK_['B'][d['sk']]['piv'][ID['calf_l']][1]/.49;y=[d['wy']-.03*k,(d['wy']+d['hem'])/2-.02,d['hem']+.004];R=[]
    for h in y:
        p=V[(np.abs(V[:,1]-h)<.02)&(c['m']['at']['arm']<.5)];a=np.arctan2(p[:,0],p[:,2]-d['cz']);r=np.hypot(p[:,0],p[:,2]-d['cz'])
        for i in range(10):t=i/10*2*np.pi;w=np.abs((a-t+np.pi)%(2*np.pi)-np.pi)<.30;R.append(round(float(np.percentile(r[w],60)),4) if w.any() else .2)
    return dict(y=[round(float(v),4) for v in y],r=R,cz=round(float(d['cz']),4),slit=1 if c['m'].get('slit') is not None else 0)
def body(name,q=60):
    d=pickle.load(open(f'/home/claude/adam/fg_{name}.pkl','rb'));L=[];X=[]
    for i,r in enumerate(d['lod']):
        L.append(mesh(r['V'],r['U'],r['N'],r['W'],r['T'],r['mat'],flex=r.get('flex')));pl=r['planes'];g=lambda k:u8(pl[k]);X.append(dict(S=r['S'],a=webp(np.vstack([np.hstack([g('nx'),g('ny')]),np.hstack([g('ao'),g('m')])]),f'b_{name}{i}.webp',(q,66)[i])))
    print('тело',name,[len(r['T']) for r in d['lod']],[len(x['a'])*3//4096 for x in X],'КБ');return dict(sk=d['sk'],**(dict(floor=round(float(d['floor']),4),kind=d['kind']) if 'floor' in d else dict(etek=etek(name,d))),lod=L,tex=X,wy=round(float(d['wy']),4),hem=round(float(d['hem']),4),cz=round(float(d['cz']),4))
# ---------- головы: общая сетка, у каждой свои точки
def eyegrid(e):
    a_,b_=12,9;V=[];U=[];T=[]
    for j in range(b_+1):
        for i in range(a_+1):x=(i/a_-.5)*2*1.02;y=(j/b_-.5)*2*.78;d=np.array([x,y,max(.32,1.30-.60*(x*x+y*y)**.5)]);d/=np.linalg.norm(d);V.append(e['c']+d*e['r']*1.004);U.append((x*.5+.5,y*.5+.5))
    for j in range(b_):
        for i in range(a_):t=j*(a_+1)+i;T+=[(t,t+1,t+a_+2),(t,t+a_+2,t+a_+1)]
    V=np.array(V);return V,np.array(U),np.array(T),(V-e['c'])/e['r']
def sheya(h,v):
    """шея под воротом чуть тоньше, чем у модели: кожа не проступает сквозь рубаху"""
    pv=SK_['B'][HH[h]['sex']]['piv'];n,hd=pv[ID['neck']],pv[ID['head']];kk=(hd[1]-n[1])/.094;s_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));f=1-.14*(1-s_(n[1]+.044*kk,n[1]+.082*kk,v[:,1]));zc=n[2]+(v[:,1]-n[1])*(hd[2]-n[2])/(hd[1]-n[1]);return np.c_[v[:,0]*f,v[:,1],zc+(v[:,2]-zc)*f]
def qulaq(h,v):
    """женщинам под кимешеком уши прижать: платок облегает голову, а не уши"""
    if h not in('zha','ana','kelin','aje'):return v
    e=HH[h]['eye']['l']['c'];k=HH[h]['eye']['l']['r']/.0155;y,z=v[:,1]-e[1],v[:,2]-e[2];q=(z<-.045*k)&(y>-.085*k)&(y<.045*k);w=.0665*k;o=v.copy();x=np.abs(v[:,0]);o[q,0]=np.sign(v[q,0])*np.minimum(x[q],w+.12*np.maximum(x[q]-w,0));return o
def lash_i():
    # какие точки века берём — одни и те же у всех голов
    e=HH['er']['eye']['l'];l1,l2=e['l1'],e['l2'];k=e['r']/.0155;w=1 if l1[:30,1].mean()>l2[:30,1].mean() else 2;l=(l1 if w==1 else l2);idx=np.arange(13,30);q=l[idx];o=np.argsort(q[:,0]);idx=idx[o];q=q[o];return w,idx[(q[:,0]-e['c'][0])>-.0082*k]
LI=lash_i()
def lash(h,M,lod):
    """ресницы верхнего века: полоска от края века вперёд; при моргании едет вместе с веком"""
    H=HH[h];e=H['eye']['l'];k=e['r']/.0155;which,idx=LI;s=(e['l1'] if which==1 else e['l2'])[idx].copy()
    for _ in range(2):s[1:-1]=(s[:-2]+2*s[1:-1]+s[2:])/4
    n=len(s);t=np.linspace(0,1,n);o_=(s-e['c'])/np.linalg.norm(s-e['c'],axis=1)[:,None];V=[];U=[];D=[];d=M['lash'][which][idx]
    for i in range(n):
        u=np.sin(np.pi*(.16+.74*t[i]));V+=[s[i]+o_[i]*.0003*k,s[i]+(o_[i]*.0040+np.array([0,.0024,0]))*u*k];U+=[(t[i],0),(t[i],1)];D+=[d[i],d[i]*1.15]
    T=[]
    for i in range(n-1):T+=[(2*i,2*i+2,2*i+3),(2*i,2*i+3,2*i+1)]
    N=np.repeat(o_,2,0);return np.array(V),np.array(U),np.array(T),N,np.array(D)
def head_mesh(n,lod):
    """сетка лица: кожа (две половины), глаза, ресницы; возвращает общее и функцию точек для любой головы"""
    L=low(n);f=L[0];nv=len(L[1]);uv=np.stack([SUA[ST[L[1]]][:,k][:,0]*(1-L[2]-L[3])+SUA[ST[L[1]]][:,k][:,0]*0 for k in(0,)],1) if False else put(SUA,L);U=np.vstack([uv,np.c_[1-uv[:,0],uv[:,1]]]);T=np.vstack([f,f[:,::-1]+nv]);M=D_['morph'];mo={k:np.vstack([put(M[k][SV],L),put(M[k][SV],L)*[-1,1,1]]) for k in('blink','smile','talk')};nk=put(ISN.astype(float)[:,None],L)[:,0]
    e0=eyegrid(HH['er']['eye']['l']);ls=lash('er',M,lod);ne,nl=len(e0[0]),len(ls[0]);parts=[(U,T,np.zeros(2*nv))]
    UE=[];TE=[];o=2*nv
    for s in(1,-1):
        UE.append(np.c_[(e0[1][:,0] if s>0 else 1-e0[1][:,0])*.5+(0 if s>0 else .5),e0[1][:,1]]);TE.append((e0[2] if s>0 else e0[2][:,::-1])+o);o+=ne
    for s in(1,-1):UE.append(ls[1]);TE.append((ls[2] if s>0 else ls[2][:,::-1])+o);o+=nl
    U=np.vstack([U]+UE);T=np.vstack([T]+TE);mat=np.r_[np.zeros(2*nv),np.full(2*ne,1.),np.full(2*nl,2.)]
    # веса: шея и голова
    B=SK_['B']['m'];X=np.vstack([put(HH['er']['V'][SV],L)]*1);W=np.zeros((o,NB));from scipy.spatial import cKDTree
    bi=SK_['body'];d,j=cKDTree(B['V'][bi]).query(X,k=5);w=1/(d+.004)**2;w/=w.sum(1)[:,None];Wh=(B['W'][bi][j]*w[...,None]).sum(1);k=np.zeros((nv,NB));k[:,ID['head']]=Wh[:,ID['head']];k[:,ID['neck']]=Wh[:,ID['neck']];k[:,ID['spine2']]=Wh.sum(1)-k.sum(1);W[:nv]=k;W[nv:2*nv]=k;W[2*nv:,ID['head']]=1
    zero=lambda a:np.zeros((a,3));mor={q:np.vstack([mo[q],zero(2*ne),ls[4]*(q=='blink'),ls[4]*(q=='blink')*[-1,1,1]]) for q in mo}
    def pts(h):
        v=put(HH[h]['V'][SV],L);N=put(HH[h]['N'][SV],L);v=qulaq(h,sheya(h,v));N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];e=eyegrid(HH[h]['eye']['l']);l=lash(h,M,lod);m=np.array([-1,1,1.]);return np.vstack([v,v*m,e[0],e[0]*m,l[0],l[0]*m]),np.vstack([N,N*m,e[3],e[3]*m,l[3],l[3]*m])
    o4,w4=top4(W);s8=lambda d:np.round(np.clip(d/.012,-1,1)*127).astype(np.int8);print('голова',lod,'точек',o,'граней',len(T));return dict(n=o,U=b64(np.round(np.clip(U,0,1)*65535).astype('<u2').T.copy()),B=b64(o4.T.copy()),W=b64(w4.T.copy()),E=b64(np.c_[np.full(o,255),np.zeros(o),mat,np.zeros(o)].astype(np.uint8).T.copy()),I=b64(T.astype('<u2')),bl=b64(s8(mor['blink']).T.copy()),sm=b64(s8(mor['smile']).T.copy()),tk=b64(s8(mor['talk']*.40).T.copy())),pts
def lip_(h):
    # где рот: высота смыка губ и насколько он впереди
    y=lipline(h)[2];V=HH[h]['V'];m=(np.abs(V[:,0])<.006)&(np.abs(V[:,1]-y)<.004)&(V[:,2]>0);return [round(float(y),4),round(float(V[m,2].max()),4)]
def handaxes():
    # оси кисти в покое: f — вдоль пясти, t — к большому пальцу, n — куда смотрит ладонь (левая рука), l — длина пясти
    from tulga import heads;o={}
    for sk in'mfk':
        B=SK_['B'][sk];H,_=heads(B['V0']);M=B['M']['hand_l'];p=lambda n:(M@np.r_[H[n],1])[:3];w=p('hand_l');f=p('middle_01_l')-w;l=np.linalg.norm(f);f=f/l;t=p('index_01_l')-p('pinky_01_l');t=t-f*(t@f);t/=np.linalg.norm(t);n=np.cross(f,t);o[sk]=dict(f=f.round(4).tolist(),t=t.round(4).tolist(),n=n.round(4).tolist(),l=round(float(l),4))
    return o
def clipq(c,fps=None):
    L=quat(local(c['G']));skip=[ID[n] for n in('fa_l','fb_l','th_l','fa_r','fb_r','th_r','toe_l','toe_r')];keep=[i for i in range(NB) if i not in skip];q=np.where(L[...,3:]<0,-L,L)[:,keep,:3];return dict(n=len(L),T=round(c['T'],3),d=round(c['d'],3),sk=c['sk'],h=round(float(SK_['B'][c['sk']]['piv'][0][1]),4),R=np.round((c['r'])*1000).astype(int).ravel().tolist(),Q=b64(np.round(q*32767).astype('<i2').transpose(0,2,1).copy()))
import qol
HAND=dict(m=('middleage_asian_male',(.74,.62,.52)),o=('old_asian_male',(.98,.94,.90)),f=('middleage_asian_female',(.86,.76,.68)))
def hands(lod):
    L=qol.lowhand((640,240)[lod]);U=qol.uv(L);T=np.vstack([L[0],L[0][:,::-1]+len(U)]);U=np.vstack([U,U]);out={};W=None
    for s in'mfk':
        B=SK_['B'][s];v=qol.put(B['V'][qol.HV],L);N=vnormals(B['V'],tris([tuple(f) for f in SK_['F']]));n=qol.put(N[qol.HV],L);m=np.array([-1,1,1.]);w=qol.put(B['W'][qol.HV],L);R=w.copy()
        for a in('hand','fa','fb','th','larm'):R[:,ID[a+'_r']]=w[:,ID[a+'_l']];R[:,ID[a+'_l']]=0
        out[s]=dict(P=b64(pos(np.vstack([v,v*m]))),N=b64(nrm(np.vstack([n,n*m])).T.copy()));W=np.vstack([w,R]) if s=='m' else W
    o,w=top4(W);n=len(U);print('руки',lod,n,len(T));return dict(n=n,U=b64(np.round(np.clip(U,0,1)*65535).astype('<u2').T.copy()),B=b64(o.T.copy()),W=b64(w.T.copy()),E=b64(np.c_[np.full(n,255),np.zeros(n),np.full(n,3),np.zeros(n)].astype(np.uint8).T.copy()),I=b64(T.astype('<u2')),of=out)
def hat(o,uvk=8.,bone='head'):
    # у уборов развёртка идёт несколько раз по кругу: храним в доле от uvk
    n=len(o['V']);W=np.zeros((n,NB));W[:,ID[bone]]=1;return mesh(o['V'],np.clip(o['U'],0,uvk)/uvk,o['N'],W,o['T'],o['mat'],ao=o['ao'],flex=o['flex'])
def tayaq48():
    # таяқ старика на 48-й кости: начало осей у нижнего конца
    from shashy import tayaq
    def f(l):o=dict(tayaq(l));o['V']=o['V']+np.array([0,.98,0]);n=len(o['V']);W=np.zeros((n,48));W[:,47]=1;return mesh(o['V'],np.clip(o['U'],0,8.)/8.,o['N'],W,o['T'],o['mat'],ao=o['ao'],flex=o['flex'])
    return [f(l) for l in(0,1)]
if __name__=='__main__':
    bodies=[a for a in sys.argv[1].split(',')] if len(sys.argv)>1 else ['er'];hs=sys.argv[2].split(',') if len(sys.argv)>2 else ['er','ata']
    J=dict(par=PA,hb=handaxes(),rig={s:np.round(SK_['B'][s]['piv'],4).ravel().tolist() for s in'mfk'},body={},head=dict(lod=[],of={}),hand=dict(lod=[],tex={}),hat={})
    for b in bodies:J['body'][b]=body(b)
    P=[]
    for i,n in enumerate((2400,800)):
        m,p=head_mesh(n,i);J['head']['lod'].append(m);P.append(p)
    for h in hs:
        if not os.path.exists(f'/home/claude/adam/t_{h}.png') or '-t' in sys.argv:make(h,**TAN[h])
        q=[p(h) for p in P];J['head']['of'][h]=dict(P=[b64(pos(a)) for a,_ in q],N=[b64(nrm(b).T.copy()) for _,b in q],tex=webp(np.asarray(Image.open(f'/home/claude/adam/t_{h}.png')),f'h_{h}.webp',68),eye=np.round(np.r_[HH[h]['eye']['l']['c'],HH[h]['eye']['l']['r']],4).tolist(),top=round(float(HH[h]['top']),4),sk=HH[h]['sex'],lip=lip_(h));print('лицо',h,len(J['head']['of'][h]['tex'])*3//4096,'КБ')
    for i in(0,1):J['hand']['lod'].append(hands(i))
    for k,(p,t) in HAND.items():J['hand']['tex'][k]=webp(qol.skin(SKP+'skins/'+SK[p],t),f'q_{k}.webp',80)
    for n,f in dict(borik=lambda l:borik('er',l),tymaq=lambda l:tymaq('er',l),qalpaq=lambda l:qalpaq('ata',l),saqal_ata=lambda l:saqal('ata','ata',l),saqal_ata2=lambda l:saqal('ata2','ata2',l),**({'dulyga':lambda l:dulyga('batyr',l),'saqal_batyr':lambda l:saqal('batyr','batyr',l)} if 'batyr' in hs else {}),**({'qalpaq_ata2':lambda l:qalpaq('ata2',l)} if 'ata2' in hs else {}),**({'taqiya_ul':lambda l:taqiya('ul',l),'tymaq_ul':lambda l:tymaq('ul',l,cards=90,shells=6)} if 'ul' in hs else {}),**({'taqiya_qyz':lambda l:taqiya('qyz',l,grow=.0075),'borik_qyz':lambda l:borik('qyz',l,cards=100,shells=6),'uki_qyz':lambda l:uki('qyz',l,tall=.004),'shash_qyz':lambda l:crown('qyz',l)} if 'qyz' in hs else {}),**{'murt_'+h_:(lambda l,h_=h_,st_=st_:saqal(h_,'murt',l,style=st_)) for h_,st_ in dict(er='a',jigit='b',keng='d',uzyn='c',myqty='a',jas='b',batyr='c').items() if h_ in hs}).items():J['hat'][n]=[hat(f(l)) for l in(0,1)]
    if 'batyr' in hs:
        # копьё в правом кулаке (рука опущена, древко стоит на земле), щит на левом предплечье лицом наружу
        from shashy import naiza,qalqan
        pv=SK_['B']['m']['piv'];hr=pv[ID['hand_r']];hl=pv[ID['hand_l']];fl=pv[ID['larm_l']]
        def spear(l):
            # копьё на своей, 48-й кости: подошва древка в начале осей, стоит вверх; куда поставить и как наклонить, решает поза стража
            o=dict(naiza(l,up=1.52,down=.88));o['V']=o['V']+np.array([0,.88,0]);n=len(o['V']);W=np.zeros((n,48));W[:,47]=1;return mesh(o['V'],np.clip(o['U'],0,8.)/8.,o['N'],W,o['T'],o['mat'],ao=o['ao'],flex=o['flex'])
        def shield(l,sd=1):
            o=dict(qalqan(l,R=.26));V=o['V'];N=o['N'];c=(hl+fl)/2+np.array([.045,-.02,.0]);V=np.c_[V[:,2],V[:,1],-V[:,0]]+c;N=np.c_[N[:,2],N[:,1],-N[:,0]]
            if sd<0:V=V*[-1,1,1];N=N*[-1,1,1];o['T']=o['T'][:,::-1]
            o['V']=V;o['N']=N;return hat(o,bone='larm_l' if sd>0 else 'larm_r')
        J['hat']['qalqan_r']=[shield(l,-1) for l in(0,1)]
        J['hat']['naiza']=[spear(l) for l in(0,1)];J['hat']['qalqan']=[shield(l) for l in(0,1)]
    J['hat']['tayaq']=tayaq48()
    from buiym import ORN;J['oyu']=webp((cv2.resize(ORN,(256,128),interpolation=cv2.INTER_AREA)*255).astype(np.uint8),'oyu.webp',80);l,a=tufts();J['shash']=webp((np.vstack([l,a])*255).astype(np.uint8),'shash.webp',72);J['clip']=json.load(open('/home/claude/adam/clips.json')) if os.path.exists('/home/claude/adam/clips.json') else {}
    s=json.dumps(J,separators=(',',':'));open('/home/claude/adam/adam.json','w').write(s);print('adam.json',len(s)//1024,'КБ, сжатый',len(gzip.compress(s.encode()))//1024,'КБ')
