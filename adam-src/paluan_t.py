# палуан: тело борца — MakeHuman (CC0), сильный, широкий в плечах, плотный, как настоящие борцы, а не культурист на диете
from tik import *
def tel(w=.34,h=1.76):
    p={'asian-male-young':1.,'universal-male-young-maxmuscle-averageweight':1-w,'universal-male-young-maxmuscle-maxweight':w,'macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions':.45,
       'torso/torso-muscle-pectoral-incr':.45,'torso/torso-muscle-dorsi-incr':.55,'torso/torso-vshape-incr':.25,'stomach/stomach-tone-incr':.45,'armslegs/upperarm-muscle-incr':.40,'armslegs/upperarm-shoulder-muscle-incr':.45,'armslegs/lowerarm-muscle-incr':.45,'armslegs/upperleg-muscle-incr':.30,'armslegs/lowerleg-muscle-incr':.30,'neck/neck-scale-horiz-incr':.35,'neck/neck-scale-depth-incr':.25}
    return tall(shape(p),h)
TEL=lambda:tel()
if __name__=='__main__':
    from see import *
    F=[f for f,g in zip(FACES,FG) if g=='body'];V=TEL();M,P,R=place(V,stance(V));Q=lbs(V,M);b=ids('body');print('рост',Q[b][:,1].max().round(3),'плечи',np.ptp(Q[b][:,0]).round(3))
    V1=BODY['m']();M1,_,_=place(V1,stance(V1));Q1=lbs(V1,M1);see([(Q-[.55,0,0],F,(.62,.40,.28)),(Q1+[.55,0,0],F,(.62,.40,.28))],'pre/paluan.jpg',az=(0,45,180),c=(0,.95,0),dist=5.0,fov=24,w=620,h=640,sub=1)
