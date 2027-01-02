# прежняя лошадь: сетка, веса и части -> old.npz
import json,base64,numpy as np
D=json.load(open('/home/claude/mal_a/out/mal.json'))['horse'];b=lambda s,t:np.frombuffer(base64.b64decode(s),t)
NM=D['names'];PV=np.array(D['pivot']).reshape(-1,3);R={}
for li,m in enumerate(D['lod']):
    n=m['n'];P=b(m['P'],'<i2').reshape(3,n).T/8000.;Dd=b(m['D'],'<i2').reshape(3,n).T/32000.;U=b(m['U'],'<u2').reshape(2,n).T/65535.;B=b(m['B'],np.uint8).reshape(4,n).T;W=b(m['W'],np.uint8).reshape(4,n).T/255.;E=b(m['E'],np.uint8).reshape(4,n).T;I=b(m['I'],'<u2').reshape(-1,3)
    print(li,'точек',n,'граней',len(I),'тело до',m.get('k'),'метки',{int(k):int((E[:,2]==k).sum()) for k in np.unique(E[:,2])},P.min(0).round(3),P.max(0).round(3))
    for k,v in dict(P=P,D=Dd,U=U,B=B,W=W,E=E,I=I).items():R[f'{k}{li}']=v
np.savez('old.npz',**R)
for i,(n,p) in enumerate(zip(NM,PV)):print(i,n,NM[D['parent'][i]] if D['parent'][i]>=0 else '-',p.round(3))
print(D['ride'])
