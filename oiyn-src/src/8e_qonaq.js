/* гость верхом (просьба Арсена 02.01.2027): куда и как едет, решает страница; здесь — гнедой конь под седлом, всадник, поводья и камча.
   o: x, z, s — место и мерка, a — куда смотрит, v — метры в секунду, w — поворот рад/с, on — в седле ли, hide — не рисовать всадника, whip — подгоняет, hi — отвечает на приветствие 0…1, look — куда повернул голову */
function qonaq(mal){const r=rnd_(2027),q=horseman(mal,'paluan',r,{hat:1,C:[44,60,112],D:[198,152,72],horse:{type:'stallion',coat:0,tack:2,size:1.03}});q.mine=1;q.p.q=.37;q.still=0;return q}
function qonaqStep(q,dt,o){const b=q.b,on=o.on,k=ease(dt,6);q.empty=!on;q.hide=!!o.hide;b.v=o.v<.15&&Math.abs(o.w)>.25?.55:o.v;b.roll=(b.roll||0)+(cl(-o.w*o.v*.034,-.24,.24)-(b.roll||0))*k;b.bend=(b.bend||0)+(cl(o.w*.42,-.55,.55)-(b.bend||0))*k;stand_(q,o.x,o.z,o.s,o.a);
  // без всадника постоит и начнёт щипать траву
  q.still=on||o.v>.1?0:q.still+dt;b.mode=q.still>3?'graze':'ride';if(q.still>3&&b.gk===undefined)b.gk=0;if(b.mode==='ride')b.g=Math.max(0,(b.g||0)-dt*1.2);
  const w={hy:cl((o.look||0)+b.bend*.9,-1,1)};if(o.whip>0){swing_(w,(o.whipT||0)%1,-1);q.whip=1}else q.whip=0;if(o.hi>.02){const e=sm(o.hi);w.hr=lerp3([-.085,.215,.24],[-.02,.40,.20],e);w.gr=-.7;w.nr=[.9,0,-.5];w.lean=.05+.10*e;w.hp=.16*e}
  ride(q,dt,w)}
