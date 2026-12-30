# чтение моделей и движений 0 A.D. (COLLADA): сетка, веса костей, скелет, кадры
import xml.etree.ElementTree as ET,numpy as np,os
N={'c':'http://www.collada.org/2005/11/COLLADASchema'};ART='/home/claude/mal/art/'
def nums(e,t=float):return np.array(e.text.split(),dtype=t) if e is not None and e.text else np.zeros(0,dtype=t)
def src(root,uri):
    s=root.find(f".//*[@id='{uri[1:]}']")
    if s.tag.endswith('vertices'):return src(root,s.find("c:input[@semantic='POSITION']",N).attrib['source'])
    f=s.find('c:float_array',N)
    if f is not None:
        st=int(s.find('.//c:accessor',N).attrib.get('stride','1'));return nums(f).reshape(-1,st)
    f=s.find('c:Name_array',N);f=f if f is not None else s.find('c:IDREF_array',N);return f.text.split()
def nodeM(n):
    M=np.eye(4)
    for e in n:
        t=e.tag.split('}')[1]
        if t=='matrix':M=M@nums(e).reshape(4,4)
        elif t=='translate':T=np.eye(4);T[:3,3]=nums(e);M=M@T
        elif t=='rotate':
            x,y,z,a=nums(e);a=np.radians(a);c,s=np.cos(a),np.sin(a);R=np.eye(4);u=np.array([x,y,z]);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]);R[:3,:3]=np.eye(3)*c+(1-c)*np.outer(u,u)+s*K;M=M@R
        elif t=='scale':M=M@np.diag([*nums(e),1])
    return M
class Dae:
    def __init__(s,f):
        s.r=r=ET.parse(ART+f if not f.startswith('/') else f).getroot();u=r.find('.//c:unit',N);s.unit=float(u.attrib.get('meter','1')) if u is not None else 1
        s.nodes={};s.order=[];vs=r.find('.//c:visual_scene',N)
        def walk(n,p):
            k=n.attrib.get('sid') or n.attrib.get('name') or n.attrib.get('id');i=n.attrib.get('id',k);s.nodes[i]=dict(name=k,id=i,parent=p,M=nodeM(n),joint=n.attrib.get('type')=='JOINT');s.order.append(i)
            for c in n.findall('c:node',N):walk(c,i)
        for n in vs.findall('c:node',N):walk(n,None)
        s.byname={}
        for i in s.order:s.byname.setdefault(s.nodes[i]['name'],i)
    def mesh(s):
        r=s.r;out=[]
        for g in r.findall('.//c:geometry',N):
            m=g.find('c:mesh',N);tri=[]
            for t in m.findall('c:triangles',N)+m.findall('c:polylist',N)+m.findall('c:polygons',N):
                I=[(i.attrib['semantic'],int(i.attrib['offset']),i.attrib['source']) for i in t.findall('c:input',N)];k=max(o for _,o,_ in I)+1
                if t.tag.endswith('polygons'):
                    P=[nums(p,int).reshape(-1,k) for p in t.findall('c:p',N)]
                else:
                    p=nums(t.find('c:p',N),int).reshape(-1,k);vc=nums(t.find('c:vcount',N),int) if t.tag.endswith('polylist') else np.full(int(t.attrib['count']),3);P=np.split(p,np.cumsum(vc)[:-1])
                off={a:o for a,o,_ in I};sr={a:b for a,_,b in I}
                for q in P:
                    for a in range(1,len(q)-1):tri.append((q[0],q[a],q[a+1]))
            tri=np.array(tri);out.append(dict(id=g.attrib['id'],P=src(r,sr['VERTEX']),Nr=src(r,sr['NORMAL']),UV=src(r,sr['TEXCOORD'])[:,:2],vi=tri[:,:,off['VERTEX']],ni=tri[:,:,off['NORMAL']],ti=tri[:,:,off['TEXCOORD']]))
        return out
    def skin(s):
        r=s.r;c=r.find('.//c:controller/c:skin',N);B=nums(c.find('c:bind_shape_matrix',N)).reshape(4,4) if c.find('c:bind_shape_matrix',N) is not None else np.eye(4)
        j=c.find('c:joints',N);J=src(r,j.find("c:input[@semantic='JOINT']",N).attrib['source']);inv=src(r,j.find("c:input[@semantic='INV_BIND_MATRIX']",N).attrib['source']).reshape(-1,4,4)
        w=c.find('c:vertex_weights',N);I={i.attrib['semantic']:(int(i.attrib['offset']),i.attrib['source']) for i in w.findall('c:input',N)};W=src(r,I['WEIGHT'][1]).ravel();vc=nums(w.find('c:vcount',N),int);v=nums(w.find('c:v',N),int).reshape(-1,len(I));L=[];o=0
        for n in vc:L.append([(int(a[I['JOINT'][0]]),float(W[a[I['WEIGHT'][0]]])) for a in v[o:o+n]]);o+=n
        return dict(B=B,J=J,inv=inv,L=L)
    def clip(s):
        T={};tm=None
        for a in s.r.findall('.//c:animation',N):
            for ch in a.findall('c:channel',N):
                sm=s.r.find(f".//*[@id='{ch.attrib['source'][1:]}']");q={i.attrib['semantic']:i.attrib['source'] for i in sm.findall('c:input',N)};t=src(s.r,q['INPUT']).ravel();o=src(s.r,q['OUTPUT'])
                if o.shape[1]==16:T[ch.attrib['target'].split('/')[0]]=(t,o.reshape(-1,4,4))
        return T
    def pose(s,T,t):
        W={}
        for i in s.order:
            n=s.nodes[i];M=n['M']
            if T and i in T:
                a,o=T[i];k=np.searchsorted(a,t)-1;k=max(0,min(len(a)-1,k));k2=min(len(a)-1,k+1);f=0 if k2==k else np.clip((t-a[k])/(a[k2]-a[k]),0,1);M=o[k]*(1-f)+o[k2]*f
            W[i]=M if n['parent'] is None else W[n['parent']]@M
        return W
def skinned(mesh,sk,W,d):
    M=[W[d.byname.get(j) or (j if j in W else d.byname.get('Horse_Neck_1'))]@sk['inv'][k] for k,j in enumerate(sk['J'])];P=mesh['P'];H=np.c_[P,np.ones(len(P))]@sk['B'].T;O=np.zeros((len(P),3))
    for i,l in enumerate(sk['L']):
        s=sum(w for _,w in l) or 1
        for j,w in l:O[i]+=(M[j]@H[i])[:3]*(w/s)
    return O
