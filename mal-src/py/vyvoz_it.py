# төбет, тазы, мысық → out/it.json: сетки, скелет, движения (повороты общие, сдвиг свой), лист масок с полотном шерсти
from ittor3 import *
from vyvoz import mesh as mesh64,quat
import gzip
G_=dict(tobet=1.045,tazy=.935,mysyq=.352);T_=['FrontToe_L','FrontToe_R','BackToe_L','BackToe_R'];OUT='/home/claude/mal/out/'
def lock(n=256,k=3,seed=4):
    '''клок шерсти: пряди от корня (верх) сужаются к кончикам, у кончиков просветы'''
    from PIL import ImageDraw
    rng=np.random.default_rng(seed);W=n*k;A=Image.new('L',(W,W),0);C=Image.new('L',(W,W),150);da,dc=ImageDraw.Draw(A),ImageDraw.Draw(C);J=[]
    for i in range(330):J.append((rng.random()*W,.62+.38*rng.random()**.6,(rng.random()-.5)*.07*W,(2.2+3.0*rng.random())*k,int(105+140*rng.random()**.8)))
    for x0,L,dr,w,c in J:
        m=26;pts=[(x0+dr*(t/m)**1.7+2.*k*np.sin(t*.5+x0),t/m*L*W) for t in range(m+1)];w_=[w*(1-(t/m)**2.2)+.4 for t in range(m+1)]
        for s_ in(-W,0,W):
            P=[(x+s_-q/2,y) for (x,y),q in zip(pts,w_)]+[(x+s_+q/2,y) for (x,y),q in zip(pts[::-1],w_[::-1])];da.polygon(P,fill=255);dc.polygon(P,fill=c)
    a=np.asarray(A.resize((n,n),Image.LANCZOS),float)/255;c=np.asarray(C.resize((n,n),Image.LANCZOS),float)/255;c=c*(.80+.20*np.linspace(0,1,n)[:,None]);return np.dstack([c,c,c,a])
def go(which=('tobet','tazy','mysyq')):
    out={};S=np.zeros((512,512,4));S[...,3]=1;Q0={}
    for i,b in enumerate(which):
        r,m0,sh,B=whole(b,0);_,m1,_,B1=whole(b,1);keep=[i for i,w in enumerate(B1['W']) if sum(x for j,x in w if DOGN[j].startswith('Tail'))<.3];B1['base']=dict(P=B1['P'][keep],W=[B1['W'][i] for i in keep]);o=clips(r,B1,G_[b],b);sp={}
        for k in('walk','trot','run'):v,e=speed(r,o[k],T_);sp[k]=round(v*o[k]['T'],3);print(b,k,'шаг, м',sp[k],e)
        sp['run']=dict(tobet=2.3,tazy=2.6,mysyq=.95)[b] # вскачь тело летит дальше, чем отмеряют ноги
        cl={}
        for k,c in o.items():
            q=quat(c['Q']);cl[k]=dict(n=len(c['Q']),T=round(c['T'],3),R=np.round(np.array(c['R'])*1000).astype(int).ravel().tolist())
            if k not in Q0:Q0[k]=q;cl[k]['Q']=q
            elif Q0[k]!=q:cl[k]['Q']=q
        out[b]=dict(names=[n.replace('_','') if False else n for n in DOGN],parent=r.parent,pivot=np.round(r.pivot,4).ravel().tolist(),speed=sp,clips=cl,lod=[dict(mesh64(m0),fur=1),dict(mesh64(m1),fur=1)],eye=[round(float(x),4) for x in eye_at(b,r,B)[0]],dir=[round(float(x),4) for x in eye_at(b,r,B)[1]],nose=[0,round(float(r.pivot[ID['Head']][1]+NOSE[b][0]),4),round(float(r.pivot[ID['Head']][2]+NOSE[b][1]),4),NOSE[b][2]]);print(b,'точек',len(m0['P']),len(m1['P']),'треугольников',len(m0['T']),len(m1['T']),'КБ',len(json.dumps(out[b]))//1024,'глаз',out[b]['eye'],flush=True)
        y,x=(i//2)*256,(i%2)*256;S[y:y+256,x:x+256,:3]=sh
    S[256:,256:]=lock()
    np.save('/tmp/pelt.npy',S);tex.save(S,OUT+'pelt.webp',86);out['pelt']=base64.b64encode(open(OUT+'pelt.webp','rb').read()).decode();s=json.dumps(out,separators=(',',':'));open(OUT+'it.json','w').write(s);print('it.json',len(s)//1024,'КБ, сжатый',len(gzip.compress(s.encode()))//1024,'КБ')
if __name__=='__main__':go()
