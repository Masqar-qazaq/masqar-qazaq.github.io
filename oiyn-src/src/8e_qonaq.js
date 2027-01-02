/* гость верхом (просьба Арсена 02.01.2027): куда и как едет, решает страница; здесь — гнедой конь под седлом, всадник, поводья и камча.
   o: x, z, s — место и мерка, a — куда смотрит, v — метры в секунду, w — поворот рад/с, on — в седле ли, hide — не рисовать всадника, whip — подгоняет, hi — отвечает на приветствие 0…1, look — куда повернул голову,
   eyes — смотрим его глазами: обе руки с поводьями подняты перед собой, корпус не кивает; bare — голову не рисовать: в ней стоит камера */
function qonaq(mal){const r=rnd_(2027),q=horseman(mal,'paluan',r,{hat:1,C:[44,60,112],D:[198,152,72],horse:{type:'stallion',coat:0,tack:2,size:1.03}});q.mine=1;q.p.q=.37;q.still=0;return q}
function qonaqStep(q,dt,o){const b=q.b,on=o.on,k=ease(dt,6);q.empty=!on;q.hide=!!o.hide;q.eyes=o.eyes?1:0;if(o.seat)q.seat=o.seat;q.ek=(q.ek||0)+((o.eyes&&q.seat?1:0)-(q.ek||0))*ease(dt,8);q.bare=!!o.bare;b.eyes=on&&q.bare&&q.eyes;b.v=o.v<.15&&Math.abs(o.w)>.25?.55:o.v;b.roll=(b.roll||0)+(cl(-o.w*o.v*.034,-.24,.24)-(b.roll||0))*k;b.bend=(b.bend||0)+(cl(o.w*.42,-.55,.55)-(b.bend||0))*k;stand_(q,o.x,o.z,o.s,o.a);
  // без всадника повод накинут на луку седла: до травы так не дотянуться — конь стоит с поднятой головой, переступает и посматривает по сторонам
  q.still=on||o.v>.1?0:q.still+dt;b.mode=q.still<1.2?'ride':'look';b.gaze=.6;b.g=Math.max(0,(b.g||0)-dt*1.2);
  const w={hy:cl((o.look||0)+b.bend*.9,-1,1)};
  if(o.eyes){const g=sm((o.v-4.2)/3.6),up=o.eyes>1?.075:0,t=sm((o.v-1.7)/1.1)*(1-g),e=cl(o.w*.05,-.05,.05),ph=b.ph*6.28318,z=.024*g*Math.cos(ph-.6)+.006*t*Math.cos(2*ph),y=.012*g*Math.cos(ph-1.6)+.008*t*Math.cos(2*ph+3);q.whip=0;w.lean=.03+.04*t+.13*g;w.rise=.10*t+.30*g;w.rh=3;w.hk=8;w.hl=[.115,.40+up+y+.03*g+Math.max(0,e)*.5,.50+z+.03*g-Math.max(0,e)];w.hr=[-.115,.40+up+y+.03*g+Math.max(0,-e)*.5,.50+z+.03*g-Math.max(0,-e)];return ride(q,dt,w)}
  if(o.whip>0){swing_(w,(o.whipT||0)%1,-1);q.whip=1}else q.whip=0;if(o.hi>.02){const e=sm(o.hi);w.hr=lerp3([-.085,.215,.24],[-.02,.40,.20],e);w.gr=-.7;w.nr=[.9,0,-.5];w.lean=.05+.10*e;w.hp=.16*e}
  ride(q,dt,w)}
