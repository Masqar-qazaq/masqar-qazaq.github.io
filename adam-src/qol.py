# кисти рук: сетка MakeHuman в позе покоя, кожа с той же фотографии
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from pisir import *;import pickle
from kozgal import ID,NM
from PIL import Image
S_=pickle.load(open('/home/claude/adam/suyek.pkl','rb'));HB=[ID[n] for n in('hand_l','fa_l','fb_l','th_l')]
def build():
    B=S_['B']['m'];V,W=B['V'],B['W'];k=W[:,HB].sum(1);F=[];U=[]
    for f,u in zip(S_['F'],S_['FU']):
        if min(k[i] for i in f)>.12 and S_['UV'][u][:,1].max()<.30:F.append(f);U.append(u)
    key={};T=[]
    for f,u in zip(F,U):q=[key.setdefault((a,b),len(key)) for a,b in zip(f,u)];T+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])] if len(q)==4 else [tuple(q)]
    K=list(key);return np.array([a for a,_ in K]),S_['UV'][[b for _,b in K]],np.array(T)
HV,HU,HT=build();u0,u1=HU.min(0),HU.max(0)
def lowhand(n):
    P=S_['B']['m']['V'][HV];m=pyfqmr.Simplify();m.setMesh(P*100,HT.astype(np.int32));m.simplify_mesh(target_count=n,aggressiveness=4,preserve_border=n>400,verbose=False);v,f,_=m.getMesh();v=np.array(v)/100;f=np.array(f).astype(int);t=Tree(P,HT);d,i,a,b=t.near(v);return f,i,a,b
def put(X,L):f,i,a,b=L;t=HT[i];return X[t[:,0]]*(1-a-b)[:,None]+X[t[:,1]]*a[:,None]+X[t[:,2]]*b[:,None]
def uv(L):q=put(HU,L);return (q-u0)/(u1-u0)*.96+.02
def skin(path,tan,S=256):
    im=np.asarray(Image.open(path).convert('RGB'),np.float32)/255.;h,w=im.shape[:2];x,y=np.meshgrid((np.arange(S)+.5)/S,(np.arange(S)+.5)/S);U=u0[0]+(x-.02)/.96*(u1-u0)[0];V=u0[1]+(y-.02)/.96*(u1-u0)[1];from teri import srgb,enc;q=srgb(cv2.remap(im,(U*w-.5).astype(np.float32),((1-V)*h-.5).astype(np.float32),cv2.INTER_AREA).clip(0,1));q=q*np.array(tan);return np.round(enc(q.clip(0,1))*255).astype(np.uint8)
if __name__=='__main__':
    print('точек',len(HV),'граней',len(HT),'развёртка',u0.round(3),u1.round(3))
    for n in(620,200):L=lowhand(n);print(n,len(L[0]),len(L[1]))
