# лошадь → at.json: сетки в формате сайта, картинки планами
import sys;sys.path[:0]=['/home/claude/janly','/home/claude/mal/py']
import json,base64,pickle,cv2,gzip,os
from vesa import *
from setka import EL
import zhal
from PIL import Image
def b64(a):return base64.b64encode(a.tobytes()).decode()
def enc(m):
    P=np.round(m['P']*8000).astype('<i2');D_=np.round(np.clip(m['D'],-1.02,1.02)*32000).astype('<i2');o,w=top4(m['W']);x=np.floor(w*255+.5).astype(int);x[:,0]+=255-x.sum(1);UV=np.round(np.clip(m['U'],0,1)*65535).astype('<u2');E=np.c_[np.round(np.clip(m['ao'],0,1)*255),np.round(np.clip(m['flex'],0,1)*255),m['mat'],np.round(np.clip(m['rigid'],0,1)*255)].astype(np.uint8);N8=np.round((m['N']+1)*127.5).astype(np.uint8)
    assert len(P)<65536;return dict(n=len(P),P=b64(P.T.copy()),U=b64(UV.T.copy()),B=b64(o.astype(np.uint8).T.copy()),W=b64(x.astype(np.uint8).T.copy()),E=b64(E.T.copy()),D=b64(D_.T.copy()),N=b64(N8.T.copy()),I=b64(m['T'].astype('<u2')))
def gray(im,f,q):
    Image.fromarray(im).save(f,'WEBP',quality=q,method=6);return base64.b64encode(open(f,'rb').read()).decode()
def lod(i,c,bk):
    V,T,uv,Nn=bk['V'],bk['T'],bk['uv'],bk['N'];n=len(V);ear=np.zeros(n,bool);ear[np.unique(T[V[T][:,:,1].max(1)>1.905])]=1
    P=np.vstack([V,V*[-1,1,1]]);Q=np.vstack([T,T[:,::-1]+n]);U=np.vstack([uv,uv]);NN=np.vstack([Nn,Nn*[-1,1,1]]);W=weights(P,Q,(10,4,1)[i],np.r_[ear,ear]);m=dict(P=to_bind(P,W),U=U,N=NN,W=W,T=Q,D=np.zeros_like(P),ao=np.ones(2*n),flex=np.zeros(2*n),mat=np.zeros(2*n),rigid=np.zeros(2*n));L=[m]
    k_=np.c_[NN];H_=ID[HP+'Head'];
    # нормали головы тоже поворачиваем
    a=np.radians(9.);k=(W[:,H_]+W[:,ID[HP+'ear_L']]+W[:,ID[HP+'ear_R']])[:,None];c_,s_=np.cos(a),np.sin(a);R_=np.c_[NN[:,0],NN[:,1]*c_-NN[:,2]*s_,NN[:,1]*s_+NN[:,2]*c_];NN=NN*(1-k)+R_*k;NN[np.abs(NN).sum(1)<1e-6]=[0,1,0];m['N']=NN/np.linalg.norm(NN,axis=1)[:,None]
    from vid import normals
    for v,u,t,q,root,kind in zhal.mane(c,i)+zhal.tail(c,i):
        if kind!='tail': # корень у каждого столбца свой: полоса сидит на гребне шеи, а висит отвесно
            j=np.where(q<=1e-9)[0];root=np.repeat(v[j],np.diff(np.r_[j,len(v)]),0)
        G=c.grad(v,4e-3);G/=np.maximum(np.linalg.norm(G,axis=1),1e-6)[:,None]
        if kind=='tail':
            ax=np.array([0,0,-.760]);e=v-np.c_[0*v[:,0],v[:,1],np.full(len(v),-.755)];e/=np.maximum(np.linalg.norm(e,axis=1),1e-6)[:,None];W=tail_w(v);L.append(dict(P=v,U=u,N=e,W=W,T=t,D=np.zeros_like(v),ao=np.clip(.45+.55*q,0,1),flex=np.clip((1.35-v[:,1])/1.2,0,1),mat=np.full(len(v),2.),rigid=np.zeros(len(v))));continue
        if kind=='fore':W=np.zeros((len(v),NB));W[:,H_]=1
        else:W=weights(root,np.zeros((0,3),int),0) if False else raw(root);z=root[:,2];hd=ss(-.045,.055,z-1.035+(root[:,1]-1.74)*.10)[:,None];W=W*(1-hd);W[:,[H_]]+=hd;W[:,ID[HP+'ear_L']]=0;W[:,ID[HP+'ear_R']]=0;W/=W.sum(1)[:,None]
        r0=to_bind(root,W);v0=to_bind(v,W);k=W[:,[H_]];Rg=np.c_[G[:,0],G[:,1]*c_-G[:,2]*s_,G[:,1]*s_+G[:,2]*c_];G=G*(1-k)+Rg*k;L.append(dict(P=r0,U=u,N=G/np.linalg.norm(G,axis=1)[:,None],W=W,T=t,D=v0-r0,ao=np.clip(.50+.5*q,0,1),flex=q,mat=np.ones(len(v)),rigid=np.full(len(v),.16 if kind=='mane' else .85)))
    o=0;T=[]
    for x in L:T.append(x['T']+o);o+=len(x['P'])
    M={k:np.concatenate([x[k] for x in L]) for k in('P','U','N','W','D','ao','flex','mat','rigid')};M['T']=np.vstack(T);print('подробность',i,'точек',o,'треугольников',len(M['T']));return M,len(m['T'])
def planes(bk,S2,f,q1,q2,vm=None):
    """планы в один серый лист: рельеф u, рельеф v, затенение, шерсть; ниже маски в половину размера"""
    P=bk['planes'];S=bk['S'];g=lambda k,s:np.round(np.clip(cv2.resize(P[k],(s,s),interpolation=cv2.INTER_AREA) if s!=S else P[k],0,1)*255).astype(np.uint8);h=S//2
    a=np.vstack([np.hstack([g('nx',S),g('ny',S)]),np.hstack([g('ao',S),g('hair',S)])]);b=np.vstack([np.hstack([g('pts',h),g('stripe',h)]),np.hstack([g('belly',h),g('skin',h)])]);x=gray(a,f+'_a.webp',q1);y=gray(b,f+'_b.webp',q2);print('  картинки',S,len(x)*3//4096,'КБ',len(y)*3//4096,'КБ');return x,y
if __name__=='__main__':
    c=whole(detail=False);B=pickle.load(open('at_bake.pkl','rb'));out=dict(lod=[],tex=[])
    for i,bk in enumerate(B):
        m,nb=lod(i,c,bk);out['lod'].append(dict(enc(m),k=nb*3));x,y=planes(bk,0,f'tex{i}',(72,70,66)[i],(70,66,60)[i]);out['tex'].append(dict(S=bk['S'],a=x,b=y))
    l,a=zhal.strands();im=np.dstack([np.round(l*255)]*3+[np.round(a*255)]).astype(np.uint8);Image.fromarray(im,'RGBA').resize((1024,1024)).save('strand.webp','WEBP',quality=60,method=6,alpha_quality=70);out['strand']=base64.b64encode(open('strand.webp','rb').read()).decode();print('пряди',len(out['strand'])*3//4096,'КБ')
    a=np.radians(9.);pv=r.pivot[ID[HP+'Head']];p=EL-pv;e=pv+np.array([p[0],p[1]*np.cos(a)-p[2]*np.sin(a),p[1]*np.sin(a)+p[2]*np.cos(a)]);d=np.array([0,D[1]*np.cos(a)-D[2]*np.sin(a),D[1]*np.sin(a)+D[2]*np.cos(a)]);out['eye']=np.round(e,4).tolist();out['nose']=np.round(d,4).tolist()
    s=json.dumps(out,separators=(',',':'));open('at.json','w').write(s);print('at.json',len(s)//1024,'КБ, сжатый',len(gzip.compress(s.encode()))//1024,'КБ; глаз',out['eye'],'морда',out['nose'])
