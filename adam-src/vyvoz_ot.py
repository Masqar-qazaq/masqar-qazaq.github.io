# сидящие люди (юрта, очаг) → otyr.js: тела и уборы, которых нет у ходящих: python3 vyvoz_ot.py er_s,qart_s,…
from vyvoz_ad import *
if __name__=='__main__':
    J=dict(body={},hat={})
    for b in sys.argv[1].split(','):J['body'][b]=body(b,int(os.environ.get('Q','58')))
    if 'sabi' in J['body']:from vyvoz_n import sabi;sabi(J)
    HT=dict(taqiya_er=lambda l:taqiya('er',l),taqiya_ata=lambda l:taqiya('ata',l))
    for n,f in HT.items():J['hat'][n]=[hat(f(l)) for l in(0,1)]
    # косы девочки: и у той, что сидит, и у той, что бегает по аулу
    from shashy import ortim
    def kos(l,n='qyzbala'):o=ortim(n,'k','qyz',l);return mesh(o['V'],np.clip(o['U'],0,8.)/8.,o['N'],o['W'],o['T'],o['mat'],ao=o['ao'],flex=o['flex'])
    J['hat']['ortim_qyz']=[kos(l) for l in(0,1)];J['hat']['ortim_qyz_s']=[kos(l,'qyz_s') for l in(0,1)]
    s=json.dumps(J,separators=(',',':'));j="// сидящие люди юрты и очага: продолжение adam.js. Тела и кожа — MakeHuman (CC0). Исходники — adam-src (otyr*.py, vyvoz_ot.py)\n(()=>{const J="+s+";globalThis.ADAM?.more?globalThis.ADAM.more(J):(globalThis.ADAMQ??=[]).push(J)})();\n";open('/home/claude/adam/otyr.js','w',encoding='utf8').write(j);print('otyr.js',len(j)//1024,'КБ, сжатый',len(gzip.compress(j.encode()))//1024,'КБ')
