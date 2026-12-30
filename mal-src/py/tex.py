# масти и шерсть: один лист 1024×1024 для лошадей (семь мастей и полотно гривы), 512×512 для верблюда
import numpy as np,sys
from PIL import Image
from scipy import ndimage as nd
A='/home/claude/mal/art/textures/skins/'
def rgb(p):return np.asarray(Image.open(A+p).convert('RGB'),float)/255
def fill(im,mask):
    """фон вокруг выкройки закрасить ближайшим цветом, чтобы издали не темнели швы"""
    i=nd.distance_transform_edt(~mask,return_distances=False,return_indices=True);return im[i[0],i[1]]
def cover(UV,T,w,h):
    from PIL import ImageDraw
    m=Image.new('L',(w,h));d=ImageDraw.Draw(m)
    for t in T:d.polygon([(UV[a][0]*w,(1-UV[a][1])*h) for a in t],fill=255)
    return np.asarray(m)>0
def tone(im,sat=1.,gain=1.,tint=(1,1,1),gam=1.):
    l=(im@np.array([.3,.59,.11]))[...,None];o=(l+(im-l)*sat)*gain*np.array(tint);return np.clip(o,0,1)**gam
def horses(UV,T):
    m=cover(UV,T,512,256);m=nd.binary_erosion(m,iterations=1);g=lambda n:fill(rgb(f'skeletal/horse_{n}.png'),m)
    base=g('gray');yy,xx=np.mgrid[0:256,0:512]
    bay=tone(g('bay_02')*.55+g('cherrybay')*.45,.86,.82);red=tone(g('palomino_01')*.62+g('palomino_02')*.38,.80,.80,(1.02,.93,.82));dun=tone(g('beige'),.62,.92,(1.,.96,.88))
    L=[bay,tone(g('cherrybay'),.80,.72),red,dun,tone(g('black'),.9,1.05,(1.05,1.,.96)),tone(g('gray'),1.,.86,(1.,.985,.95)),tone(g('dark_chestnut'),.85,1.12,(1.05,.92,.80))]
    S=np.zeros((1024,1024,4));S[...,3]=1
    for k,t in enumerate(L):S[k//2*256:k//2*256+256,k%2*512:k%2*512+512,:3]=t
    h=Image.open(A+'props/horse/hair_gray.png').convert('RGBA');h=np.asarray(h,float)/255;a=h[...,3];l=h[...,:3]@np.array([.3,.59,.11]);ok=a>.5;l=l/np.percentile(l[ok],92);l=fill(l[...,None],ok)[...,0];S[768:,512:,:3]=np.clip(l,0,1)[...,None]*.92;S[768:,512:,3]=np.clip(a*1.25,0,1)
    return S
def hair_tile():
    h=Image.open(A+'props/horse/hair_gray.png').convert('RGBA');h=np.asarray(h,float)/255;a=h[...,3];l=h[...,:3]@np.array([.3,.59,.11]);ok=a>.5;l=l/np.percentile(l[ok],92);l=fill(l[...,None],ok);return np.dstack([np.clip(l,0,1)]*3+[np.clip(a*1.25,0,1)])
def camels(UV,T):
    a,b=rgb('skeletal/animal_camel_a.png'),rgb('skeletal/animal_camel_b.png');m=nd.binary_erosion(cover(UV,T,512,512),iterations=1);c=fill(tone(a*.55+b*.45,.92,1.02,(1.02,.97,.90)),m);S=np.zeros((512,1024,4));S[...,3]=1;S[:,:512,:3]=c;h=hair_tile();h[...,:3]*=.92;S[:256,512:]=h;S[256:,512:,:3]=.5;return S
def save(S,f,q=74):
    im=Image.fromarray((np.clip(S,0,1)*255+.5).astype(np.uint8),'RGBA' if S.shape[2]==4 else 'RGB');im.save(f,'WEBP',quality=q,method=6,alpha_quality=80);import os;print(f.split('/')[-1],im.size,os.path.getsize(f)//1024,'КБ');im.convert('RGB').save(f.replace('.webp','.jpg'),quality=88)
if __name__=='__main__':
    from geo import *
    r=pony();b=r.soup()[0];save(horses(b['UV'],b['T']),'/home/claude/mal/out/coat.webp')
