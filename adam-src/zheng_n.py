# где у рубашки малыша рукав, а где бок: по выкройке. Общая разметка рассчитана на взрослых и метила бок как рукав
from tik_n import *
p='/home/claude/adam/tk_jeide_n.pkl';d=pickle.load(open(p,'rb'));V=TEL()*SC;X=np.asarray(d['V0'])*SC;H,_=heads(V);ar=np.zeros(len(X));ys=np.linspace(H['thigh_l'][1]-.1,H['upperarm_l'][1]+.02,40);wd=[]
for y in ys:
    c,A,R=hull(V,y);wd.append(max(R[np.abs(np.abs(A)-np.pi/2)<.25].max(),.01))
for s,g in(('l',1),('r',-1)):
    a,b,c=H['upperarm_'+s],H['lowerarm_'+s],H['hand_'+s];r=np.full(len(X),9.);q=np.zeros(len(X))
    for P,Q,o in((a,b,0.),(b,c,np.linalg.norm(b-a))):
        d_=Q-P;L=np.linalg.norm(d_);t=np.clip(((X-P)@d_)/L/L,-.3 if o==0 else 0,1.4 if o else 1);e=np.linalg.norm(X-P-t[:,None]*d_,axis=1);k=e<r;r=np.where(k,e,r);q=np.where(k,o+t*L,q)
    half=np.interp(X[:,1],ys,wd)+.052;ar[(X[:,0]*g>0)&(r<.118)&(q>.030)&((X[:,0]*g>half)|(q>.17))]=1
print('рукав',int(ar.sum()),'было',int((np.ravel(d['m']['at']['arm'])>.5).sum()),'из',len(ar));d['m']['at']['arm']=ar;pickle.dump(d,open(p,'wb'))
