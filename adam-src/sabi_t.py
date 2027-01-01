# младенец около года: тело MakeHuman (CC0), рост 0.78 м. Проба: показать тело и голову
from see import *
from tik import tall
from better import baby
import sys
def tel(w=.55,g=(.5,.5),child=.06):
    d=[]
    for s,k in zip(('male','female'),g):d+=[(f'asian-{s}-baby',(1-child)*k),(f'asian-{s}-child',child*k),(f'universal-{s}-baby-averagemuscle-averageweight',(1-child)*k*(1-w)),(f'universal-{s}-baby-averagemuscle-maxweight',(1-child)*k*w),(f'universal-{s}-child-averagemuscle-averageweight',child*k)]
    return d
if __name__=='__main__':
    F=[f for f,g in zip(FACES,FG) if g=='body'];P=[]
    for i,w in enumerate((.0,.5,1.)):
        V=tall(shape(tel(w)),.78);H,_=heads(V) if 'heads' in globals() else ({},0);P.append((V+np.array([i*.62-.62,0,0]),F,(.62,.40,.28)))
    see(P,'pre/sabi.jpg',az=(0,40,90),c=(0,.38,0),dist=3.6,fov=26,w=640,h=420,sub=1)
