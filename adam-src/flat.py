# дописать к сшитому несмятую выкройку (V0): крой повторяется, ткань не роняем
import tik,sys,pickle
from kiim import bpy
def go(n):
    keep={}
    def sim(v,f,*a,**k):keep['v']=v;keep['f']=f;return v
    def save(nm_,**k):
        p=f'/home/claude/adam/tk_{nm_}.pkl';d=pickle.load(open(p,'rb'));assert len(d['V'])==len(keep['v']) and len(d['F'])==len(keep['f']),(len(d['V']),len(keep['v']));d['V0']=keep['v'];pickle.dump(d,open(p,'wb'));print('выкройка',nm_,len(keep['v']))
    tik.simulate=sim;tik.save=save;bpy.ops.wm.read_factory_settings(use_empty=True);getattr(tik,n)()
for n in sys.argv[1:]:go(n)
