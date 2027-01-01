# батыр: короткий халат, поверх кольчуга до середины бедра с рукавом до локтя, зерцало на груди и спине, пояс, сапоги
from f_men import *
def armour(P,c):
    V,T,k,wy,m,piv,sk,d=c['V'],c['T'],c['k'],c['wy'],c['m'],c['piv'],c['sk'],c['d'];r=vest(d,sk,k,wy-.30*k,off=.013,vn=None,arm=.255,smooth=12,necky=.004);kt=Tree(r['V'],r['T']);kn=vnormals(r['V'],r['T']);rb=P[0]
    # халат, рубаху — под кольчугу; что закрыто целиком, выбрасываем
    x0=np.asarray(d['V0']);out=np.full(len(V),-1.)
    for (a,u),g in zip(armplanes(sk),(1,-1)):out=np.where(x0[:,0]*g>0,np.minimum((x0-a)@u-.255*k,.118*k-np.linalg.norm(np.cross(x0-a,u),axis=1)),out)
    D=V.copy();tor=out<0;D[tor]=under(V[tor],kt,.007*k,.05*k,kn);rb['hV']=D;dt=Tree(D,T);rb['lo']=[hide(*q,kt,r['at']['edge'],k,.030,.06) for q in light(D,T,3000,900)]
    def fmail(X,G,A):
        # тяжёлое железо почти не мнётся: мелкая волна и утолщённый край
        e=A['edge']/k;return ((noise3(X,26/k,5)-.5)*.0030+.0016*np.exp(-((e-.004)/.004)**2))*k,ss(.0075,.0055,e),1-.25*np.exp(-(e/.006)**2)
    mail=dict(n='mail',hV=r['V'],hT=r['T'],lo=light(r['V'],r['T'],1900,520),k=.80,mat=6,at=r['at'],V0=r['x0'],w='skirt',fine=fmail)
    pl=[plate(r,kt,k,piv,g) for g in(1,-1)];i=[n for n,p in enumerate(P) if p['n']=='belt'][0];P[i]=silver(r['V'],r['T'],wy,k,h=.052,th=.007,pitch=.050)
    P[:]=[p for p in P if p['n'] not in('collar',)];P[1:1]=[mail]+pl
def plate(r,kt,k,piv,g,R=.086):
    """айна — круглое железное зерцало, выгнутое, с узором по кругу"""
    y=piv[ID['spine2']][1]+.115*k;o=np.array([0,y,.5*g]);t,i,u,v=kt.ray(o[None],np.array([[0,0,-1.*g]]),1.);c=o+np.array([0,0,-g*t[0]]);n=np.array([0,.10,g*1.]);n/=np.linalg.norm(n);a_=np.cross([0,1.,0],n);a_/=np.linalg.norm(a_);b_=np.cross(n,a_)
    def disc(nr,na):
        V=[c+n*(.021*k)];T=[]
        for i in range(1,nr+1):
            q=i/nr
            for j in range(na):t=j/na*2*np.pi;h=.021*(1-q**2.2)+.0035*(q<1);V.append(c+(a_*np.cos(t)+b_*np.sin(t))*R*k*q+n*(h*k-(.006*k if i==nr else 0)-.10*(R*k*q*np.cos(t))**2/ (k*.10)*.55))
        for j in range(na):T.append((0,1+j,1+(j+1)%na))
        for i in range(nr-1):
            for j in range(na):A=1+i*na+j;B=1+i*na+(j+1)%na;T+=[(A,A+na,B+na),(A,B+na,B)]
        return np.array(V),np.array(T)
    hv,ht=disc(26,72)
    def fine(X,G,A):
        x=(X-c)@a_/k;y_=(X-c)@b_/k;q=np.hypot(x,y_)/R;an=np.arctan2(y_,x);o_=orn(an/(2*np.pi)*6,(q-.42)/.40)*(q>.43)*(q<.81);h=o_*.0011+.0016*np.exp(-((q-.38)/.02)**2)+.0016*np.exp(-((q-.86)/.02)**2)+.0012*np.exp(-((q-.10)/.03)**2);return h*k,np.clip(1-.0*q,0,1),1-.25*o_
    return dict(n='ayna'+('A' if g>0 else 'B'),hV=hv,hT=ht,lo=[disc(3,18),disc(2,10)],k=1.5,mat=4,w='skin',fine=fine)
def run():men('batyr','kopa',belt='kumis',extra=armour,hemtop=.44,S=1024)
if __name__=='__main__':run()
