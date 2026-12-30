# драка айғырлар: на дыбы, бьёт передними, бросается — движения из 0 A.D. (horse_promotion, horse_attack_03, horse_attack_01), ставим на землю нашу лошадь; лягается — своё, решателем
from rig import *
import poses
H_='Horse_'
def ground(r,c,lock='back',n0=None):
    """копыта на земле: сдвигаем корень так, чтобы опорные стояли, где стояли"""
    Q,R=c['Q'],np.array(c['R'],float);S=[(H_+'Hoof_L',poses.SOLE['L'],'f'),(H_+'Hoof_R',poses.SOLE['R'],'f'),(H_+'Hoof_back_L',poses.SOLB['L'],'b'),(H_+'Hoof_back_R',poses.SOLB['R'],'b')];out=[];z0=None;off=0.;last=None
    for q,t in zip(Q,R):
        G,O,_=r.fk(q,t);P=np.array([O[r.id[j]]+G[r.id[j]]@(np.array(p,float)-r.pivot[r.id[j]]) for j,p,_ in S]);dy=-P[:,1].min();b=P[2:]
        i=int(b[:,1].argmin());z=b[i,2]
        if last is None:base=z
        else:
            # та же опорная нога — без скольжения, сменилась — продолжаем с её места
            if last[0]==i:off=last[1]-z
            else:off=last[1]-last[2][last[0]]+0*z if False else off
        out.append([t[0]*0,t[1]+dy,t[2]+off]);last=(i,z+off,b[:,2]+off)
    return np.array(out)
def kick(r):
    """лягнул двумя задними: перед упёрся, круп вверх, ноги выстрелили назад и вернулись"""
    st=r.clip('animation/quadraped/pony_idle_a.dae',times=[0.]);base=(st['Q'][0],st['R'][0]);p=poses.Poser(r,base);at,G=p.fk(*base);leg=poses.leg
    s0={k:at(leg(k)[4],poses.SOLE[k]) for k in 'LR'};b0={k:at(leg(k,1)[4],poses.SOLB[k]) for k in 'LR'}
    # круп, наклон корпуса, задние копыта: вверх, назад; голова вниз
    path=[(.0,.0,0,0,.0),(-.05,.03,.0,.0,.12),(.06,.16,.22,-.10,.30),(.17,.34,.62,-.45,.48),(.20,.42,.98,-.92,.55),(.18,.40,.86,-.84,.52),(.12,.26,.45,-.36,.36),(.04,.10,.12,-.05,.18),(-.03,.02,.0,.0,.06)];x0=None;Q=[];R=[]
    for up,pit,hy,hz,hd in path:
        free=[(H_+'Spine','x')]+[(b,'x') for k in 'LR' for b in leg(k)]+[(b,'x') for k in 'LR' for b in leg(k,1)]+[(H_+'Neck','x'),(H_+'Head','x')]
        def T(at,G):
            e=[]
            for k in 'LR':
                h=at(leg(k)[4],poses.SOLE[k]);e+=[(h-np.array([s0[k][0],0,s0[k][2]]))*6];w=.10 if k=='L' else -.02
                h=at(leg(k,1)[4],poses.SOLB[k]);e+=[(h[1:]-np.array([max(0,hy+w*(hy>.2)),b0[k][2]+hz]))*5]
            e+=[[(poses.pitch(G,H_+'Spine',r)-pit)*3],[(at(H_+'Spine',r.pivot[0])[1]-(r.pivot[0][1]+base[1][1]+up))*4],[(poses.pitch(G,H_+'Head',r)-poses.pitch(p.fk(*base)[1],H_+'Head',r)-hd)*.6]];return e
        q,t,o=p.solve(free,T,x0=x0,reg=.03,shift=True,lim={leg(k)[2]:(-.05,2.) for k in 'LR'});x0=o.x;Q.append(q);R.append(t);at,G=p.fk(q,t);print('  лягнул: невязка',round(o.cost,3),'копыто',at(leg('L',1)[4],poses.SOLB['L']).round(2),'круп',round(float(t[1]),2))
    Q=np.array(Q)
    for f in range(1,len(Q)):
        m=(Q[f]*Q[f-1]).sum(-1)<0;Q[f][m]*=-1
    return dict(Q=Q,R=np.array(R),T=.95)
def clips(r):
    out={}
    for k,f,n,a,b in(('rear','horse_promotion',22,.0,1.),('box','horse_attack_03',15,.0,1.),('dash','horse_attack_01',15,.0,1.)):
        e=Dae('animation/quadraped/'+f+'.dae');ts=next(iter(e.clip().values()))[0];t0,t1=ts[0],ts[-1];c=r.clip('animation/quadraped/'+f+'.dae',times=np.linspace(t0+(t1-t0)*a,t0+(t1-t0)*b,n));c['R']=ground(r,c);c['T']=float((t1-t0)*(b-a));out[k]=c
    out['kick']=kick(r);return out
if __name__=='__main__':
    from kino import frames;from PIL import Image
    r=pony();C=clips(r);L=[]
    for k,c in C.items():
        print(k,'кадров',len(c['Q']),'с',round(c['T'],2),'корень y',c['R'][:,1].min().round(2),c['R'][:,1].max().round(2),'z',c['R'][:,2].min().round(2),c['R'][:,2].max().round(2));L.append(frames(c['Q'],c['R'],k,9))
    S=Image.new('RGB',(2700,300*len(L)));[S.paste(x,(0,i*300)) for i,x in enumerate(L)];S.save('/home/claude/mal/pre/tobeles.jpg',quality=88)
