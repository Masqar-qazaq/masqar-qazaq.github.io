/* ---------- жер: трава, земля и тени (просьба Арсена 30.12.2026: «чтобы всё было как в жизни») ---------- */
// былинки, тени и землю вблизи рисует jer.js; пока он не загрузился, стоит прежняя трава
const JERJS=/^http/.test(location.protocol)?'@PRE@jer.js?v=@NUM@':'';let jerGot=0,jerKit=null,jerOf=null,jerMap=null,jerTrod=null,litMap=null,jerAll=[],jerAt=0,jerWay=false;
const jer=()=>{if(!many||!sods)return null;if(jerGot<2){if(!jerGot&&JERJS&&(!T||grow>=1))depot(JERJS,'jer',v=>{jerGot=v});return null}if(!(globalThis.JER?.v>=1))return null;jerKit??=globalThis.JER({get gl(){return gl},get many(){return many},get rug(){return GT.rug},get M(){return M},get R(){return R},get U(){return U},sun:[Math.sin(SUN),Math.cos(SUN)],feed});return jerKit.ready(SH.sky)?jerKit:null};
// кто стоит на земле: x, z, единиц в метре, полуширина и рост в метрах, насколько примял траву
function stood(){const L=[],far=30,add=(x,z,s,r,h,f,q)=>{const d=Math.hypot(x-eye[0],eye[1],z-eye[2]);if(d<far*s)L.push({x,z,s,r,h,f,q,d,near:FIRES.some(([a,b])=>Math.hypot(a-x,b-z)<10*s)})};
  for(const p of crew.all)if(p.inn===-1&&p.k!==PYRE)add(p.x,p.z,p.s,p.k===SITTER?.33:.24,p.k===SITTER?1.25:1.7,p.k===SITTER?0:.30,p.k===SITTER?1:.9);
  if(malKit&&flock===aul&&!cave)for(const b of malKit.list){if(b.rides||b.man)continue;const k=b.size*(b.pet||1),S=Math.sin(b.a),C=Math.cos(b.a),l=b.lie||0;for(const q of b.pet&&b.pet<.4?[0]:[-.55,.5])add(b.x+S*q*k*b.s,b.z+C*q*k*b.s,b.s*k,.34+.22*l,b.kind==='camel'?2:1.4,.25+.6*l,.8)}
  if(oiynKit&&played===plays)for(const b of oiynKit.list.concat(oiynKit.soya||[]))if(!b.rides)add(b.wx,b.wz,b.s*(b.h||1),.26,1.7,.3,.9);
  // камера «Кино» стоит низко: вокруг неё трава примята, иначе былинка закроет полкадра
  if(fly?.kn&&fly.way===2){const s=fly.kn.s,y=fly.kn.p[1]/s;if(y<1.5)L.push({x:fly.kn.p[0],z:fly.kn.p[2],s,r:.95-.3*y,h:0,f:1,q:0,d:0,near:false})}
  return L}
const takhta=()=>jerAll.length?jerAll:jerAll=FIRES.flatMap(([x,z],k)=>[-2,-1,0,1,2].map(i=>{const t=i*1.0472,s=ell(x,z),[a,b]=bySeat(k,s,Math.sin(t)*2.45,-Math.cos(t)*2.45);return{x:a,z:b,s,r:1.0,h:.33,f:0,q:.9,d:99,near:1,bench:1}}));
function sward(tm,dim,now){const J=jer();if(!J||crew?.of!==aul||!footMap)return false;if(jerOf!==aul){jerOf=aul;jerAll=[];J.world({f:aul.f,n:aul.n,ell,fires:FIRES});jerMap=null}if(jerMap!==footMap||jerTrod!==trod){jerMap=footMap;jerTrod=trod;J.ground(footMap,litMap);jerWay=false}
  // тропинки дорисовываются понемногу, потом карта один раз уходит в видеокарту
  if(!jerWay&&(jerWay=J.paths(footMap))){gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,GT.foot);gl.texImage2D(gl.TEXTURE_2D,0,gl.LUMINANCE,gl.LUMINANCE,gl.UNSIGNED_BYTE,footMap);J.ground(footMap,litMap)}
  if(!calm)J.step({dt:Math.min(.1,Math.max(0,now-jerAt)/1000),snow:S.snow,day,wind:[WIND[0],WIND[2],Math.min(1.6,.45+.65*(S.wind||1))],eye,men:crew.all.filter(p=>p.inn===-1&&p.k<6&&!p.post),beasts:malKit&&flock===aul&&!cave?malKit.list:[]});jerAt=now;
  const g=S.snow*.95,G=S.green,fc=[[.0122,.0105,.070],[.0116,.0165,.075],[.0132,.0098,.090]].map(([a,b,c])=>{const x=a+(b-a)*G;return x+(c-x)*g});
  J.frame({eye,F,R,U,lx:lens.x*(1+Math.abs(cam.ox)),ly:lens.y*(1+Math.abs(cam.oy)),px:cv.height/2/lens.y,lush,men:stood().concat(takhta()),fires:FIRES,t:calm?2:tm%3600,wind:[WIND[0],WIND[2],Math.min(1.5,.35+.65*(S.wind||1))],sun:[Math.sin(SUN),Math.cos(SUN)],snow:S.snow,green:G,day,kovyl:S.kovyl,tulip:S.tulip,autumn:S.litter,wet:S.rain,lit:(T?soft01(grow):1)*(dim?.45:1),fire:flick(now),dim:1,fog:[...fc,.0110-.0038*S.snow]});return true}
// тени: от заката и у стен юрт
const jerShade=()=>{if(jerKit&&jerOf===aul&&jerKit.ready())jerKit.shade({eye,px:cv.height/2/lens.y,sun:[Math.sin(SUN),Math.cos(SUN)],snow:S.snow,k:T?soft01((grow-.9)/.3):1})};
