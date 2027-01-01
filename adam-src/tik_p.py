# шаровары палуана: широкие, в сапоги; ткань падает на тело в Blender. python3 tik_p.py shalbar
from tigu import *;import pickle,sys
from paluan_t import TEL
from tik_n import leg_r,save
def shalbar():
    V=TEL();H,_=heads(V);hy=H['thigh_l'][1];wy=H['spine_01'][1]+.035;L=[];e0=.040
    for y,e in((hy-.09,e0),(hy-.03,e0),(hy+.05,e0),(wy-.03,e0*.8),(wy+.03,e0*.6)):c,_,R=hull(V,y);L.append((y,c,R+e))
    P=[shell(L)]
    for s in'lr':
        a,b,c=H['thigh_'+s],H['calf_'+s],H['foot_'+s];r=leg_r(V,a,b);q=leg_r(V,b,c);print(s,np.round(r,3),np.round(q,3));d=(c-b)/np.linalg.norm(c-b);e=.046
        P.append(tube([a+(a-b)*.05,a+(b-a)*.18,a+(b-a)*.45,a+(b-a)*.75,b,b+(c-b)*.30,b+(c-b)*.55,c+d*.0],[max(r[0],.115),r[0]+e,r[1]+e,r[2]+e*1.2,max(r[3],q[0])+e*1.25,q[1]+e*1.0,q[1]+e*.62,q[3]+e*.4]))
    # штанины раздельные: шаг на ладонь ниже паха, между ногами просвет, а не сплошная юбка
    yc=hy-.150
    for i,sd in((1,1.),(2,-1.)):
        v_,f_=P[i];v_=np.array(v_,float);g_=np.where(v_[:,1]<yc,.016,.016-(v_[:,1]-yc)*3.);v_[:,0]=np.where(v_[:,0]*sd<g_,g_*sd,v_[:,0]);P[i]=(v_,f_)
    v,f=union(P,.0080);zc={s:(H['calf_'+s],H['foot_'+s]) for s in'lr'}
    def keep(p):
        if p[1]>wy:return False
        for s,(b,c) in zc.items():
            d=(c-b)/np.linalg.norm(c-b)
            if (p-c)@d>-.10 and p[0]*c[0]>0:return False
        return True
    v,f=cut(v,f,keep);v=hem_(v,f);pin=np.zeros(len(v));g=v.copy();c,A_,R=hull(V,wy);on=v[:,1]>wy-.022;a=np.arctan2(v[:,0]-c[0],v[:,2]-c[1]);t=np.interp(a,A_,R,period=2*np.pi)+.010;g[on,0]=c[0]+np.sin(a[on])*t[on];g[on,2]=c[1]+np.cos(a[on])*t[on];pin[on]=1.
    # и низ заправлен в голенище
    for s,(b,c_) in zc.items():
        d=(c_-b)/np.linalg.norm(c_-b);q=(v-c_)@d;lo=(q>-.150)&(v[:,0]*c_[0]>0);ax=c_+np.outer(q,d);w=v-ax;l=np.linalg.norm(w,axis=1);rr=.052;k=np.minimum(1,rr/np.maximum(l,1e-6));g[lo]=(ax+w*k[:,None])[lo];pin[lo]=np.maximum(pin[lo],.9)
    V0=v.copy();B_=steps(V);w=simulate(v,f,B_,pin=pin,goal=g,frames=70,bend=12.,mass=.42,tens=28.);save('shalbar_p',V=w,F=f,m=dict(wy=wy,hem=H['foot_l'][1],at=dict(arm=np.zeros(len(v)))),V0=V0)
if __name__=='__main__':
    for n in sys.argv[1:]:globals()[n]()
