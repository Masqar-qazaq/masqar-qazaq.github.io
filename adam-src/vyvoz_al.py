# люди игр → alan.js: палуан (скелет p, шаровары с кушаком, кожа торса и рук одним листом); грузится после adam.js. python3 vyvoz_al.py
from vyvoz_ad import *
SP=SK_['B']['p'];SH=SK_['B']['m']['piv'][ID['head']]-SP['piv'][ID['head']] # ставим так, чтобы голова пришлась на место обычной мужской: головы и усы общие
def axes(sk):
    from tulga import heads;B=SK_['B'][sk];H,_=heads(B['V0']);M=B['M']['hand_l'];p=lambda n:(M@np.r_[H[n],1])[:3];w=p('hand_l');f=p('middle_01_l')-w;l=np.linalg.norm(f);f=f/l;t=p('index_01_l')-p('pinky_01_l');t=t-f*(t@f);t/=np.linalg.norm(t);n=np.cross(f,t);return dict(f=f.round(4).tolist(),t=t.round(4).tolist(),n=n.round(4).tolist(),l=round(float(l),4))
def tone(h):
    # цвет шеи на листе головы: под него подгоняем кожу тела
    im=srgb(np.asarray(Image.open(f'/home/claude/adam/t_{h}.png').convert('RGB'),float)/255.);H,W=im.shape[:2];return im[int(.905*H):int(.955*H),int(.02*W):int(.24*W)].mean((0,1))
def paluan(J,q=60):
    import vyvoz_ad;d=pickle.load(open('/home/claude/adam/fg_paluan.pkl','rb'));d['floor']=float(SH[1]);d['kind']='at'
    for r in d['lod']:r['V']=r['V']+SH
    pickle.dump(d,open('/home/claude/adam/fg__paluan.pkl','wb'));b=body('_paluan',q);J['body']['paluan']=b
    t=pickle.load(open('/home/claude/adam/teri_p.pkl','rb'));J['rig']['p']=np.round(SP['piv']+SH,4).ravel().tolist();J['hb']['p']=axes('p');J['hand']['p']=[mesh(r['V']+SH,r['U'],r['N'],r['W'],r['T'],np.full(len(r['V']),3)) for r in t['lod']];im=np.asarray(Image.open('/home/claude/adam/t_paluan.png'));J['palm']['paluan']=webp(im,'q_paluan.webp',76);ref=t['ref']*t['tan'];J['tone']={h:np.round(tone(h)/ref,3).tolist() for h in('er','jigit','keng','uzyn','myqty','jas','batyr')};S_=pickle.load(open('/home/claude/adam/tk_er_s.pkl','rb'))['sit'];J['malda']=dict(h=round(float(S_['piv'][0][1]-S_['floor'])*1.06,4),G={ID[n+s]:np.round(S_['rel'][ID[n+s]][:3,:3],4).ravel().tolist() for n in('thigh','calf','foot','toe') for s in('_l','_r')});print('кожа',len(J['palm']['paluan'])*3//4096,'КБ; тон шеи',J['tone'],'сдвиг',SH.round(4))
def boyjet(J,q=60,h='kelin'):
    # бойжеткен: всадница қыз қуу — платье, камзол, тақия с үкі, две косы
    from shashy import ortim,crown,uki
    J['body']['boyjet']=body('boyjet',q);J['hat'].update(taqiya_boi=[hat(taqiya(h,l,grow=.0075)) for l in(0,1)],uki_boi=[hat(uki(h,l,tall=.004)) for l in(0,1)],shash_boi=[hat(crown(h,l)) for l in(0,1)])
    def kos(l):o=ortim('boyjet','f',h,l);return mesh(o['V'],np.clip(o['U'],0,8.)/8.,o['N'],o['W'],o['T'],o['mat'],ao=o['ao'],flex=o['flex'])
    J['hat']['ortim_boi']=[kos(l) for l in(0,1)]
def save(J,f,src):
    s=json.dumps(J,separators=(',',':'));j="// люди игр: продолжение adam.js. Тела и кожа — MakeHuman (CC0). Исходники — adam-src ("+src+")\n(()=>{const J="+s+";globalThis.ADAM?.more?globalThis.ADAM.more(J):(globalThis.ADAMQ??=[]).push(J)})();\n";open('/home/claude/adam/'+f,'w',encoding='utf8').write(j);print(f,len(j)//1024,'КБ, сжатый',len(gzip.compress(j.encode()))//1024,'КБ')
if __name__=='__main__':
    # борцы и всадница — разные файлы: телефон берёт только того, кто рядом
    E=lambda:dict(body={},hat={},rig={},hb={},hand={},palm={});A=sys.argv[1:] or['paluan','boyjet']
    if 'paluan' in A:J=E();paluan(J);save(J,'alan.js','paluan_t.py, teri_p.py, f_paluan.py, vyvoz_al.py')
    if 'boyjet' in A:J=E();boyjet(J);save(J,'boyjet.js','f_ayel.py, shashy.py, vyvoz_al.py')
