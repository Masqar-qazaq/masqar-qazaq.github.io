# палуан: шаровары, кушак, сапоги (кожа — teri_p.py)
from kur import *
import f_men
def paluan():
    sk='p';d=pickle.load(open('/home/claude/adam/tk_shalbar_p.pkl','rb'));V=d['V'];T=tris([tuple(f) for f in d['F']]);B=SK_['B'][sk];piv=B['piv'];k=piv[ID['calf_l']][1]/.49;wy0=V[:,1].max();cz=float(piv[ID['spine1']][2]);wy=wy0-.030*k
    # ткань снята со стоячей позы MakeHuman: переносим в позу покоя скелета
    print('верх штанов',wy0.round(3),'низ',V[:,1].min().round(3),'таз',piv[ID['pelvis']].round(3))
    def fine(X,G,A):return((noise3(X*np.array([1,.45,1]),26/k,8)-.5)*.0042*k+(noise3(X,90/k,3)-.5)*.0010*k,np.zeros(len(X)),np.ones(len(X)))
    P=[dict(n='shalbar',hV=V,hT=T,lo=light(V,T,2300,700),k=1.,mat=5,w='cloth',fine=fine)]
    arm=np.zeros(len(V));P.append(f_men.sash(V,T,wy,k,arm,h=.115,seed=5));P+=boots(sk,bt=(620,190),top=.40,pants=False)
    return figure('paluan',sk,P,wy,.40,cz,1024,cloth='shalbar_p')
if __name__=='__main__':paluan()
