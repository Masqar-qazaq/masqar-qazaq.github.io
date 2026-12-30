# лошадь целиком для сайта: три подробности с ушами, веса костей, картинки
import sys;sys.path[:0]=['/home/claude/janly','/home/claude/mal/py']
from pech import *
import nizkaya,ushi
from scipy.spatial import cKDTree
def with_ear(V,T,nt,na):
    e=ushi.ear(nt=nt,na=na,th=.0026);n=len(V);tin=(e['ins'][e['T']].mean(1)>.6)
    # низ уха прячем в голову
    return np.vstack([V,e['V']]),np.vstack([T,e['T']+n]),np.r_[np.zeros(len(T),bool),np.ones(len(e['T']),bool)],np.r_[np.zeros(len(T),bool),tin]
def head_warp(V):
    """голове в развёртке места больше"""
    return nizkaya.warp(V,1.45)*1.
def run(quick=False):
    t=time.time();L=pickle.load(open('low.pkl','rb'));c=full();out=[]
    for i,(S,nt,na) in enumerate(((1024,11,8),(512,6,5),(256,4,4))):
        if quick:S//=2
        V,T,ear,inn=with_ear(*L[i],nt,na);bake.warp=head_warp;bake.ear_in=inn;r=bake(V,T,S,c,ear=ear,quick=quick or i==2);r['S']=S;out.append(r);print('подробность',i,'треугольников',2*len(r['T']),'точек',2*len(r['V']),round(time.time()-t,1),flush=True)
    pickle.dump(out,open('at_bake.pkl','wb'));P=out[0]['planes'];q=lambda k:cv2.resize((P[k]*255).astype(np.uint8),(640,640),interpolation=cv2.INTER_AREA);cv2.imwrite('bake.jpg',np.vstack([np.hstack([q(k) for k in a]) for a in(('nx','ny','ao','hair'),('pts','stripe','belly','skin'))]),[1,85])
if __name__=='__main__':run(len(sys.argv)>1)
