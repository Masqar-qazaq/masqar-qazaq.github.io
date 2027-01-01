# сапоги и штаны сидящих — заранее (numba), чтобы ткань Blender падала и на них: python3 otyr_a.py
import sys;sys.path[:0]=['/home/claude/adam','/home/claude/janly']
from buiym import *
import pickle
O={}
for sk,top in(('m',.42),('f',.42),('k',.46)):
    b,p=leg(sk,top=top,baggy=.86);b2=thin(*b,1500);p2=thin(*p,900);O[sk]=dict(b=b,p=p,lo=[(b2,'l'),(flip(b2),'r'),(p2,'l'),(flip(p2),'r')]);print(sk,len(b[1]),len(p[1]),len(b2[1]),len(p2[1]))
pickle.dump(O,open('/home/claude/adam/ot_boots.pkl','wb'))
