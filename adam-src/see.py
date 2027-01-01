# посмотреть сетки: see([(V,F,цвет),…], файл, углы)
from kor import *
def see(parts,path,az=(0,60,180),c=(0,.85,0),dist=5.2,fov=22,w=360,h=620,samples=16,sub=0):
    s,L=scene(w,h,samples)
    for V,F,col in parts:
        o=mesh('m',np.asarray(V),F,sub=sub);nt,b=mat(o,'m');b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=.75
    from PIL import Image
    S=Image.new('RGB',(w*len(az),h))
    for i,a in enumerate(az):shoot('/tmp/see.jpg',np.array(c),az=a,dist=dist,fov=fov,L=L);S.paste(Image.open('/tmp/see.jpg'),(i*w,0))
    S.save(path,quality=92)
if __name__=='__main__':
    import pickle
    a=pickle.load(open(sys.argv[1],'rb'));see(a['parts'],a['path'],**a['k'])
