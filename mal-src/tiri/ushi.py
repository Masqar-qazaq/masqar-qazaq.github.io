# уши: свёрнутый лист с толщиной; возвращает сетку левого уха (правое — зеркало) и рамку для шерсти
import sys;sys.path.insert(0,'/home/claude/janly')
from at import *
def ear(L=.150,nt=60,na=36,th=.0022,turn=0.):
    B=H(.012,-.004,.052);a=np.array([.20,.95,.24]);a/=np.linalg.norm(a);f=np.array([.62+turn,0,.78]);f-=a*(f@a);f/=np.linalg.norm(f);q=np.cross(a,f)
    t=np.linspace(-.10,1,nt);r=np.interp(t,[-.1,0,.12,.35,.60,.80,.93,1],[.0235,.0235,.0250,.0290,.0255,.0165,.0075,.0012]);F=np.radians(np.interp(t,[-.1,0,.12,.35,.6,.85,1],[178,172,150,118,100,82,60]))
    C=B+a*(L*t)[:,None]+f*(.010*np.sin(np.clip(t,0,1)*2.2)-.006*np.clip(t,0,1)**2)[:,None]+np.array([1,0,0])*(-.012*np.clip(t,0,1)**2)[:,None]
    ph=np.linspace(-1,1,na);out=[];inn=[]
    for i in range(nt):
        g=ph*F[i];n=-f*np.cos(g)[:,None]+q*np.sin(g)[:,None];e=C[i]+f*r[i]*.35;ed=1-np.abs(ph)**6*.75;out.append(e+n*(r[i]+th*.5*ed)[:,None]);inn.append(e+n*np.maximum((r[i]-th*.5*ed)*np.clip((t[i]+.06)/.20,0,1)**.7,.0002)[:,None])
    O_=np.array(out).reshape(-1,3);I_=np.array(inn).reshape(-1,3);n0=len(O_);T=[]
    for i in range(nt-1):
        for j in range(na-1):
            k=i*na+j;T+=[[k,k+1,k+na],[k+1,k+na+1,k+na],[n0+k,n0+k+na,n0+k+1],[n0+k+1,n0+k+na,n0+k+na+1]]
        for j in(0,na-1):
            k=i*na+j;q_=[[k,k+na,n0+k],[k+na,n0+k+na,n0+k]];T+=q_ if j==0 else [x[::-1] for x in q_]
    j=(nt-1)*na;T+=sum([[[j+k,j+k+1,n0+j+k],[j+k+1,n0+j+k+1,n0+j+k]] for k in range(na-1)],[])
    V=np.vstack([O_,I_]);T=np.array(T)
    from vid import normals
    N_=normals(V,T);c0=np.repeat(C+f*r[:,None]*.35,na,0)
    if ((O_-c0)*N_[:n0]).sum(1).mean()<0:T=T[:,::-1];N_=-N_
    tt=np.r_[np.repeat(t,na),np.repeat(t,na)];pp=np.r_[np.tile(ph,nt),np.tile(ph,nt)];ins=np.r_[np.zeros(n0),np.ones(n0)];return dict(V=V,T=T,N=N_,t=tt,ph=pp,ins=ins,axis=a,front=f)
if __name__=='__main__':
    import pickle;from vid import *
    d=pickle.load(open('at2.pkl','rb'));e=ear();V=[d['b']['V'],d['h']['V'],e['V'],e['V']*[-1,1,1]];T=[d['b']['T'],d['h']['T'],e['T'],e['T'][:,::-1]];N_=[d['b']['N'],d['h']['N'],e['N'],e['N']*[-1,1,1]]
    o=0;Q=[]
    for v,t in zip(V,T):Q.append(t+o);o+=len(v)
    V=np.vstack(V);T=np.vstack(Q);N_=np.vstack(N_);C=H(.20,-.05)
    S=sheet([view(V,T,C+np.array([2.,.1,.0]),C,22,1000,800,N=N_),view(V,T,C+np.array([1.0,.15,1.8]),C,22,1000,800,N=N_),view(V,T,C+np.array([.0,.3,2.0]),C,22,1000,800,N=N_),view(V,T,(3.3,1.45,3.1),(0,1.0,.1),30,1000,800,N=N_)],2);cv2.imwrite('at3.jpg',S,[1,86])
