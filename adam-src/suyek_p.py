# скелет палуана: пятое тело, 'p'
from suyek import *;from paluan_t import TEL;import os
V=TEL();M,P,R=place(V,stance(V));Q=lbs(V,M);b=ids('body');piv=np.array([P[src(n)] for n in NM]);p='/home/claude/adam/suyek.pkl';S=pickle.load(open(p,'rb'));S['B']['p']=dict(piv=piv,V=Q,V0=V,W=W27,M={n:M[src(n)] for n in NM});pickle.dump(S,open(p+'.tmp','wb'));os.replace(p+'.tmp',p);print({n:piv[ID[n]].round(3).tolist() for n in NM},'низ',Q[b][:,1].min().round(4),'верх',Q[b][:,1].max().round(4));m=S['B']['m']['piv'];print('k p/m',piv[ID['calf_l']][1],m[ID['calf_l']][1])
