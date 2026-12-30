# упаковка игроков в oiyn.json: точки, часть и вещество, затенение, кости и веса; рядом упрощённая фигура для дали
import sys,json,base64,pickle,gzip;sys.path.insert(0,'/home/claude/folk');sys.argv=['x']
src=open('/home/claude/folk/export.py',encoding='utf8').read();exec(src[:src.index('for name in ORD:')])
b64=lambda a:base64.b64encode(a.tobytes()).decode();out={}
def face(V,F):
    isl=islands(len(V),F)
    for r_ in np.unique(isl):
        t=isl[F[:,0]]==r_;c=V[isl==r_].mean(0);a,b,e=V[F[t,0]]-c,V[F[t,1]]-c,V[F[t,2]]-c
        if (a*np.cross(b,e)).sum()<0:F[t]=F[t][:,::-1]
    return F
def mesh(V,F,part,mat,ao,bi,bw):
    P=np.round(V*8000).astype('<i2');W=np.floor(bw*255+.5).astype(int);W[:,0]+=255-W.sum(1);E=np.c_[part*16+mat,np.round(np.clip(ao,0,1)*255)].astype(np.uint8)
    return dict(n=len(V),P=b64(P.T.copy()),E=b64(E.T.copy()),B=b64(bi.astype(np.uint8).T.copy()),W=b64(W.astype(np.uint8).T.copy()),I=b64(F.astype('<u2')))
for name in('paluan','bala','tore','qyz'):
    d=pickle.load(open(f'/home/claude/oiyn/out/{name}.pkl','rb'));V=d['V'];F=face(V,np.array(d['F']));M=d['mat'].copy();part=d['part'];q=d['q']
    if name in('qyz','bala'):M[M==8]=1
    if name=='tore':M[(part==1)&(M==1)]=1
    ao=shade(V,F);cold=np.isin(M,[12,13])
    if cold.any():
        ix=np.where(~cold)[0];mp=-np.ones(len(V),int);mp[ix]=range(len(ix));ao[ix]=shade(V[ix],mp[F[~cold[F[:,0]]]])
    ao[(part==1)&(M==2)]=np.maximum(ao[(part==1)&(M==2)],.70);w=np.zeros(len(V))
    v2,f2,p2,m2,_,a2=far(V,F,part,M,w,ao);near=np.array([np.argmin(((V-v)**2).sum(1)+9*(part!=p)) for v,p in zip(v2,p2)])
    r=lambda v:[round(float(x),4) for x in v];mid=(q['hip_l']+q['hip_r'])/2;sp=q['sp'];hd=d['hand'];piv=[mid,np.array([0,sp[1],sp[2]]),q['neck'],q['sh_l'],q['el_l'],q['sh_r'],q['el_r'],q['hip_l'],q['knee_l'],q['ankle_l'],q['hip_r'],q['knee_r'],q['ankle_r'],hd['l']['o'],hd['r']['o']]
    rob=V[(part==0)];out[name]=dict(h=d['h'],piv=[x for p in piv for x in r(p)],ha=[r(q['ha_l']),r(q['ha_r'])],fy=[r(hd['l']['y']),r(hd['r']['y'])],fz=[r(hd['l']['z']),r(hd['r']['z'])],fx=[r(hd['l']['x']),r(hd['r']['x'])],waist=round(float(sp[1]),4),hem=round(float(rob[:,1].min()),4),neck=r(q['neck']),eye=r(d['eyes'][0]),mouth=r(d['mouth']),top=round(float(d['k']['top']),4),chin=round(float(d['k']['chin']),4),hc=round(float(d['k']['cz']),4),lod=[mesh(V,F,part,M,ao,d['bi'],d['bw']),mesh(v2,f2,p2,m2,a2,d['bi'][near],d['bw'][near])])
    print(name,len(V),len(F),'даль',len(v2),len(f2),'КБ',len(json.dumps(out[name]))//1024)
s=json.dumps(out,separators=(',',':'));open('/home/claude/oiyn/out/oiyn.json','w').write(s);print('всего',len(s)//1024,'КБ, сжато',len(gzip.compress(s.encode()))//1024)
