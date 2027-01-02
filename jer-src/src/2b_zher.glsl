/*жер*/float L2=length(d.xz),t=uE.y/max(-d.y,1e-4);vec2 p=uE.xz+d.xz*t;float R2=dot(p,p),R1=sqrt(R2),G=uSea.y+.28*max(0.,uAir.w);
// мера места: к краю аула юрты, люди и трава мельче
float e=R1<10.?mix(uEl.x,uEl.y,clamp((R1-4.)/6.,0.,1.)):R1<18.?mix(uEl.y,uEl.z,(R1-10.)/8.):mix(uEl.z,uEl.w,clamp((R1-18.)/10.,0.,1.)),tm=t/e;
vec2 f=p*.0144927+.5;float inn=step(max(abs(f.x-.5),abs(f.y-.5)),.498);vec3 L=texture2D(uField,f).rgb*inn;float o=mix(1.,texture2D(uFoot,f).r,inn*uFt),tr=1.-o;L*=L;
float n1=ns(p*.42+3.),n2=ns(p*1.7+9.),n3=ns(p*.11+5.),m=smoothstep(.34,.66,n1*.5+n2*.3+n3*.2),v=ns(p*6.1+4.),far=smoothstep(10.,45.,t),fm=smoothstep(12.,70.,tm);
// кусок степи 3×3 метра, снятый сверху, в двух мерах, и он же покрупнее для дали
float lv=clamp(log2(.25/e),0.,2.),la=2.*floor(lv*.5+.5),lb=2.*floor(lv*.5)+1.,wa=1.-min(1.,abs(lv-la));vec2 s=p*1.3333;
vec4 K=mix(texture2D(uJer,s*exp2(lb)+.37),texture2D(uJer,s*exp2(la)),smoothstep(.40,.60,wa)),C=texture2D(uJer,vec2(s.x*.8-s.y*.6,s.x*.6+s.y*.8)*.21+.61);
K.rb=mix(K.rb,C.rb,.20+.35*fm);vec2 pe=p/e;float rv=ns(pe*.42+1.)*.50+ns(pe*1.25+4.)*.32+K.a*.18,pw=smoothstep(.22,.96,tr+(rv-.5)*1.15*smoothstep(0.,.25,tr)*(1.-.55*smoothstep(.55,1.,tr)));
float z=.5+(.5-m)*.62+(v-.5)*.25+tr*.25,dr=clamp(mix(1.04,.24,G)+(z-.5)*mix(.5,.95,G),.02,1.1),st=smoothstep(K.g-.12-.25*fm,K.g+.12+.25*fm,dr),hu=fract(K.g*5.3);
vec3 gr=mix(mix(vec3(.135,.180,.045),vec3(.185,.200,.065),hu),mix(vec3(.215,.285,.080),vec3(.310,.345,.120),hu),K.b*1.6),sw=mix(mix(vec3(.230,.165,.085),vec3(.290,.225,.125),hu),mix(vec3(.470,.370,.200),vec3(.640,.540,.320),hu),K.b*1.6);
vec3 a=mix(gr,sw,st)*(K.r*K.r*1.75+.10),so=mix(vec3(.190,.142,.095),vec3(.310,.250,.175),clamp(n2*.6+v*.4+pw*.25,0.,1.))*(.45+K.a*.95);float gp=mix(.030,.95,pw);a=mix(so,a,smoothstep(gp-.03-.25*fm,gp+.05+.1*fm,K.b+.06*(1.-pw)*m));
// между былинок темно: сверху трава уже стоит настоящая
a*=1.-.34*(1.-pw)*(1.-smoothstep(40.,75.,tm))*smoothstep(.95,.25,-d.y)*uHas*(1.-uSea.x);
if(uAir.w>.01){float tp=smoothstep(.50,.64,ns(p*.23+7.)*.62+ns(p*.9+2.)*.38)*smoothstep(7.,16.,R1)*uAir.w,dt=mix(smoothstep(.54,.68,ns(p*19.)*.6+ns(p*41.+3.)*.4),.46,smoothstep(14.,60.,t));a=mix(a,mix(vec3(1.95,.10,.055),vec3(1.25,.80,.09),smoothstep(.60,.66,ns(p*.13+4.)))*.30,tp*dt*(1.-.45*far)*(1.-.8*tr)*smoothstep(34.,80.,tm)*.8);}
if(uAir.w<-.01){float fe=-uAir.w*smoothstep(.40,.68,ns(p*.19+11.)*.6+ns(p*.7+3.)*.4)*smoothstep(4.,11.,R1)*(1.-tr);a=mix(a,vec3(.40,.41,.34)*(.55+.9*K.b),fe*.55*(.4+.6*fm));}a*=1.-.32*uSea.w;
// опавший лист под деревом: вблизи каждый лист отдельно, издали — рыжий налёт
if(uSea.z>.01){float li=uSea.z*smoothstep(13.,4.5,R1)*smoothstep(.30,.70,n2*.45+v*.55+.20*(1.-R1*.08));vec3 lc=mix(vec3(.50,.30,.03),vec3(.42,.14,.025),ns(p*21.+7.));float lf=0.;for(int i=0;i<2;i++){vec2 q=pe*(i==0?8.5:11.)+float(i)*7.3,c=floor(q),j=vec2(h1(c+1.7),h1(c+5.3)),w=fract(q)-.5-(j-.5)*.34;float an=h1(c+9.1)*6.283,cs=cos(an),sn2=sin(an);w=vec2(w.x*cs-w.y*sn2,w.x*sn2+w.y*cs)*vec2(1.,1.75+.5*j.x);float r=length(w*vec2(1.-.55*w.x,1.)),k=step(h1(c+3.9),li*.95)*(1.-smoothstep(.25,.30,r));if(k>lf){lf=k;lc=mix(mix(vec3(.66,.43,.05),vec3(.52,.20,.035),j.y),vec3(.30,.17,.075),step(.72,j.x))*(.72+.5*smoothstep(.0,.05,abs(w.y))*(.6+.4*j.y));}}a=mix(a,lc,mix(lf,li*.55,smoothstep(9.,24.,tm)));}
// снег: заметён ветром, сквозь него торчит сухая трава, у огня и на тропах стаял
vec2 P1=p-vec2(1.45,3.55),P2=p-vec2(-3.2,-2.45),P3=p-vec2(3.,-2.55);float s1=spot(P1),s2=spot(P2),s3=spot(P3),cv=uSea.x*1.45;
float sn=smoothstep(1.-cv,1.20-cv,n1*.40+n2*.35+v*.22+.24-.30*tr-1.1*max(0.,s1+s2+s3-.30))*smoothstep(0.,.10,uSea.x),hs=0.,ds=0.;
if(sn>.01){vec2 w=vec2(p.x*.8776-p.y*.4794,p.x*.4794+p.y*.8776);hs=ns(w*vec2(1.1,3.6)+2.)*.60+ns(w*vec2(3.1,8.5)+6.)*.28+ns(p*.7)*.5+K.a*(.05+.22*tr)*(1.-fm);ds=smoothstep(.34,.62,K.b+.14*(m-.5)-.10*n2)*(1.-.5*fm)*(1.-.6*tr)+.10*fm*m;
a=mix(a,mix(vec3(.43,.465,.515)*(.90+.20*K.a),vec3(.30,.235,.15)*(.35+K.r*1.1),clamp(ds,0.,.85)),sn*(1.-.18*pw));}
// неровности: куда падает закат, светлее. Наклон берём по соседним точкам экрана
float h=mix(mix(K.b*.085,K.a*.016,pw),hs*.34,sn)*e;vec2 px=dFdx(p),py=dFdy(p);float hx=dFdx(h),hy=dFdy(h),de=px.x*py.y-px.y*py.x;vec2 gd=abs(de)>1e-12?vec2(hx*py.y-hy*px.y,hy*px.x-hx*py.x)/de:vec2(0.);// у самых ног соседние точки экрана дают лесенку: там наклон берём прямо по картинке земли
float ne=(1.-smoothstep(4.,9.,tm))*(1.-sn);if(ne>.004){float k_=exp2(wa>.5?la:lb),du=max(1./512.,max(length(px),length(py))*1.3333*k_*.6);vec2 q_=s*k_+(wa>.5?0.:.37);vec4 k0=texture2D(uJer,q_),k1=texture2D(uJer,q_+vec2(du,0.)),k2=texture2D(uJer,q_+vec2(0.,du));vec2 hc=vec2(.085*(1.-pw),.016*pw);vec4 k4=texture2D(uJer,vec2(s.x*.6-s.y*.8,s.x*.8+s.y*.6)*k_*2.9+.43);a*=1.+ne*(.95*(k4.r-.42)+.30*(k4.a-.5));gd=mix(gd,vec2(dot(k1.ba-k0.ba,hc),dot(k2.ba-k0.ba,hc))*e*.95*k_/du,ne);}
gd*=min(1.,.9/max(length(gd),1e-4))*(1.-smoothstep(mix(7.,24.,sn),mix(34.,90.,sn),tm));
float su=max(0.,.30-dot(gd,uSun)*.85),u=-dot(p,uSun);if(u>0.)su*=1.-.62*smoothstep(1.35+.12*u,.55,abs(p.x*uSun.y-p.y*uSun.x))*(1.-smoothstep(3.,11.,u));
vec3 l=AMB*mix(vec3(1.20,1.05,.74),vec3(1.75,1.62,1.42),sn)*(.95-.22*pw)*(1.-.30*sn*clamp(length(gd),0.,1.))+DSK*(.30*g3(g0)+su*mix(1.,1.25,sn))+L*uLit*1.05+vec3(.95,.86,.70)*.030*uG*exp(-R2*.014);
if(s1+s2+s3>.01){float b=0.;if(s1>.008)b+=s1*kol(P1,0.)*(1.-.7*dot(gd,-P1/max(length(P1),.05)));if(s2>.008)b+=s2*kol(P2,1.)*(1.-.7*dot(gd,-P2/max(length(P2),.05)));if(s3>.008)b+=s3*kol(P3,2.)*(1.-.7*dot(gd,-P3/max(length(P3),.05)));l+=HOT*uFire*max(b,0.)*mix(1.,.62,sn);}l*=1.-.55*exp(-R2*.32)*min(1.,uG*3.);
l*=1.-.25*far*(1.-.6*sn);l+=vec3(.55,.66,1.)*uAir.y*.55;vec3 hb=mix(haze*.62,vec3(.018,.021,.032)+vec3(.060,.025,.010)*g3(g0),.80);
col=mix(mix(mix(mix(vec3(.0122,.0116,.0132),vec3(.0105,.0165,.0098),G),vec3(.070,.075,.090),uSea.x*.95),hb*(1.+.75*uSea.x),exp(d.y*20.)),a*l*3.5,exp(-t*mix(.0110,.0072,uSea.x)));
// после дождя на вытоптанном стоят лужи, в них небо
if(uSea.w>.04&&pw>.12){float pd=smoothstep(.50,.57,ns(pe*.55+9.)*.62+ns(pe*1.9+3.)*.38)*smoothstep(.12,.55,pw)*smoothstep(.04,.5,uSea.w)*(1.-sn);vec3 w=dusk(atan(-d.y/max(L2,1e-3)),g0)*1.15+HOT*uFire*(s1+s2+s3)*.10+L*uLit*.16;col=mix(col,w,pd*(.45+.55*pow(1.+d.y,3.)));}
if(sn>.4&&t<16.){float sk=h1(floor(p*mix(170.,60.,smoothstep(2.,14.,t))));col+=vec3(.75,.85,1.)*smoothstep(.9965,1.,sk)*(.10+1.2*dot(L,vec3(.33))+.6*(s1+s2+s3)*uFire)*(1.-t/16.)*sn*(1.-ds);}/*жер!*/
