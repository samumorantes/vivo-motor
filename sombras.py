"""GLSL of the engine. Units: metres, z up. Materials (alb,metal,rough,coat...) are decided in GEO_F, light in LUZ_F."""
COMUN='''#version 430
#define PI 3.14159265
uniform sampler3D uNoise,uVoro; uniform float uT,uFire; uniform vec3 uFog;uniform vec3 uHor,uCen,uNub;uniform vec4 uModo; // uModo: x sky (0 storm, 1 free), y clouds, z stars, w spring 0..1
vec4 ns(vec3 p){return texture(uNoise,p/16.);}                       // value -1..1 and gradient
float fbm(vec3 p,int o,float r){float a=1.,s=0.,n=0.;for(int i=0;i<o;i++){s+=a*ns(p).x;n+=a;p=p*2.+vec3(3.7,1.3,5.1);a*=r;}return .5+s/n*.5;}
vec4 fbmg(vec3 p,int o,float r){float a=1.,n=0.,f=1.;vec4 s=vec4(0);for(int i=0;i<o;i++){vec4 q=ns(p*f+float(i)*vec3(3.7,1.3,5.1));s.x+=a*q.x;s.yzw+=a*f*q.yzw;n+=a;f*=2.;a*=r;}s/=n;s*=.5;s.x+=.5;return s;}
float voro(vec3 p){return texture(uVoro,p/16.).x;}
float st(float a,float b,float x){return clamp((x-a)/(b-a),0.,1.);}
vec3 r3(float x,float a,vec3 A,float b,vec3 B,float c,vec3 C){return x<b?mix(A,B,st(a,b,x)):mix(B,C,st(b,c,x));}
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec2 h22(vec2 p){float n=h21(p);return vec2(n,h21(p+n+7.1));}
vec3 cielo(vec3 d){if(uModo.x>.5){float z=max(d.z,0.);vec3 c=mix(uHor,uCen,1.-exp(-z*3.2));if(uModo.y>0.){float k=z+.22;vec3 q=vec3(d.xy/k,uT*.02);float n=fbm(q*.8+vec3(uT*.02,0,0),7,.55);c=mix(c,uNub,uModo.y*st(.50,.68,n)*st(.0,.12,z));}
 if(uModo.z>0.){vec3 g=floor(d*150.);vec3 f=fract(d*150.)-.5;float h=h21(g.xy+g.z*7.3);c+=uModo.z*step(.985,h)*exp(-dot(f,f)*22.)*vec3(.8,.9,1.)*(.4+4.*fract(h*431.));}return c;}float z=max(d.z,0.),k=z+.16,t=2.+uT*.035;vec3 q=vec3(d.x/k+t,d.y/k,t*.6);float n=fbm(q*.85,8,.58),n2=fbm(q*2.3,5,.6);
 vec3 c=n<.5?mix(vec3(.006,.016,.042),vec3(.030,.085,.19),st(.36,.50,n)):r3(n,.50,vec3(.030,.085,.19),.60,vec3(.10,.24,.45),.72,vec3(.24,.44,.68)); c*=1.-.45*(1.-st(.45,.62,n2));
 float h=z<.05?mix(1.,.75,z/.05):mix(.75,0.,st(.05,.22,z)); c=mix(c,vec3(.030,.080,.165),h);
 vec3 o=r3(n,.36,vec3(.03,.008,.004),.55,vec3(.55,.13,.02),.72,vec3(1.3,.42,.08)); return mix(c,o,.5*uFire);}
'''
GEO_V='''#version 430
layout(std430,binding=0) readonly buffer BA{vec4 ba[];}; layout(std430,binding=1) readonly buffer BB{vec4 bb[];};
in vec3 p;in vec3 n;in vec3 tint;in vec2 mao;in vec4 bi;in vec4 bw; in vec4 ip;in vec4 iq;     // ip = position,scale   iq = yaw, first bone, random, crowd
uniform mat4 uVP;uniform float uS,uMir; invariant gl_Position; out vec3 vN,vR,vT,vW;out vec2 vM;flat out vec4 vI;
void main(){vec4 q=vec4(p,1);vec3 P=vec3(0),N=vec3(0);
 for(int i=0;i<4;i++){float w=bw[i];if(w<=0.)break;int b=(int(iq.y+.5)+int(bi[i]+.5))*3;vec4 a0=mix(ba[b],bb[b],uS),a1=mix(ba[b+1],bb[b+1],uS),a2=mix(ba[b+2],bb[b+2],uS);P+=w*vec3(dot(a0,q),dot(a1,q),dot(a2,q));N+=w*vec3(dot(a0.xyz,n),dot(a1.xyz,n),dot(a2.xyz,n));}
 float c=cos(iq.x),s=sin(iq.x);mat2 R=mat2(c,s,-s,c);P.xy=R*P.xy;N.xy=R*N.xy;P=P*ip.w+ip.xyz;vN=N;vR=p;vT=tint;vM=mao;vI=iq;vW=P;if(uMir>.5)P.z=-P.z;gl_Position=uVP*vec4(P,1);}'''
VACIO='#version 430\nin vec3 vW;uniform float uMir;void main(){if(uMir>.5&&vW.z<0.)discard;}'
GEO_F=COMUN+'''
in vec3 vN,vR,vT,vW;in vec2 vM;flat in vec4 vI; uniform sampler2DArray uFoto; uniform float uK,uMir;uniform vec3 uEye;
layout(location=0) out vec4 oN;layout(location=1) out vec4 oA;layout(location=2) out vec4 oE;layout(location=3) out vec4 oP;layout(location=4) out vec4 oG;
vec3 bump(vec3 N,vec3 g,float k){g-=N*dot(g,N);return normalize(N-g*k);}
void main(){ if(uMir>.5&&vW.z<0.)discard; int m=int(vM.x+.5);vec3 N=normalize(vN),V=normalize(uEye-vW),G;vec3 VV=V;if(dot(N,VV)<0.&&(m==3||m==1||m==4))N=-N;G=N;
 vec3 a=vec3(.5),e=vec3(0);float r=.5,me=0.,co=0.,ss=0.,tr=0.,cr=.12;
 float far=smoothstep(4.,12.,distance(uEye,vW)),hie=vI.w>=10.?vI.w-10.:0.,cro=vI.w<10.?vI.w:0.;
 if(m==0){float b=fbm(vR*3.2,5,.55);a=r3(b,.3,vec3(.70,.13,.17),.55,vec3(.86,.235,.25),.75,vec3(.94,.38,.35));a=mix(a,vec3(.97,.52,.44),vT.x);a=mix(a,vec3(.72,.10,.16),vT.y);
  float mk=(1.-st(.1,.2,voro(vR*15.)))*st(.5,.62,fbm(vR*5.,2,.55))*.62;a=mix(a,vec3(.30,.07,.08),mk);a=mix(a,vec3(.09,.012,.02),vT.z);a*=.8+.32*vI.z;float gz=vR.z>1.115?vR.z-1.203:1.027-vR.z;if(vR.z>.8&&gz>-.02)e+=a*vec3(1.,.35,.05)*.02*uK*exp(-gz*22.)*max(-vR.y*2.,0.);
  if(far<1.){vec4 g=fbmg(vR*16.,5,.55);vec3 q=vR*95.;float v0=voro(q);vec3 vg=vec3(voro(q+vec3(.2,0,0)),voro(q+vec3(0,.2,0)),voro(q+vec3(0,0,.2)))-v0;N=bump(N,g.yzw*.050+vg*.20,1.-far);}
  r=mix(.2,.5,st(.35,.7,fbm(vR*24.,3,.55)));co=.55;ss=1.;}
 else if(m==1){float x=vT.x;a=x<.35?mix(vec3(.80,.27,.28),vec3(.62,.02,.05),x/.35):r3(x,.35,vec3(.62,.02,.05),.75,vec3(.78,.012,.07),1.,vec3(.95,.09,.17));r=.32;co=.6;cr=.15;ss=.7;tr=1.;}
 else if(m==2){float z=(vR.z-1.115)/.045;e=vec3(.10,.034,.005)*uK*exp(-z*z*.55);a=vec3(.012,.013,.018);me=.55;r=mix(.13,.38,st(.4,.7,fbm(vR*30.,6,.7)));co=1.;cr=.05;}
 else if(m==3){a=vec3(.010,.022,.075);me=.7;r=mix(.16,.42,st(.4,.7,fbm(vR*22.,6,.7)));co=1.;cr=.06;}
 else if(m==4){a=vec3(.95,.56,.16);me=1.;r=.24;N=bump(N,fbmg(vR*60.,3,.55).yzw,.03*(1.-far));}
 else if(m==5){a=vec3(0);e=vec3(1,.20,0)*1.5*uK;}
 else if(m==6){a=vec3(0);e=vec3(1,.50,.03)*2.6*uK;}
 else if(m==7){a=vec3(.004);r=.03;co=1.;cr=.04;}
 else if(m==8){a=vec3(.45,.40,.55);r=.05;co=1.;cr=.03;e=vec3(.05,.10,.17);ss=.5;}
 else if(m==9){a=vec3(.80,.006,.020);r=.16;co=1.;cr=.05;ss=.35;}
 else if(m==10||m==12){a=vT*(.82+.36*fbm(vR*3.2,5,.55));if(m==10){float mk=(1.-st(.1,.24,voro(vR*13.)))*st(.45,.6,fbm(vR*5.,2,.55))*.5;a=mix(a,a*a*.8,mk);}if(far<1.){vec4 g=fbmg(vR*16.,5,.55);vec3 q=vR*80.;float v0=voro(q);vec3 vg=vec3(voro(q+vec3(.2,0,0)),voro(q+vec3(0,.2,0)),voro(q+vec3(0,0,.2)))-v0;N=bump(N,g.yzw*.055+vg*.22,1.-far);}r=mix(.2,.5,st(.35,.7,fbm(vR*24.,3,.55)));co=.55;ss=1.;}
 else if(m==11){a=vT;r=.05;co=1.;cr=.03;}
 else if(m==14){float n=fbm(vR*9.,3,.6);a=mix(vec3(.18,.48,.85),vec3(.62,.88,1.),n);r=.06;co=1.;cr=.03;ss=.8;tr=1.;e=vec3(.03,.07,.12);}
 else if(m==32){vec3 P=vW;float sn=1.-smoothstep(0.,.10,uModo.w*1.25-.12-fbm(P*.9,4,.6));if(uModo.w<=0.)sn=1.;if(uModo.w>=1.)sn=0.;vec4 g=fbmg(P*1.3,5,.5),h=fbmg(P*9.,5,.65);
  vec3 tie=r3(h.x,.35,vec3(.035,.050,.012),.5,vec3(.070,.130,.022),.7,vec3(.17,.20,.05));tie=mix(tie,vec3(.16,.075,.025),st(.55,.63,fbm(P*3.1+9.,4,.6))*.7);
  a=mix(tie,vec3(.56,.72,.92),sn);r=mix(.75,.55,sn);N=normalize(vec3(-(g.yz*mix(.10,.22,sn)+h.yz*9.*mix(.030,.010,sn)*exp(-distance(uEye,P)/12.)),1.));ss=sn*.55;float gl=step(.9965,h21(floor(P.xy*170.)))*sn*exp(-distance(uEye,P)/5.);e=vec3(.6,.75,1.)*gl*.5;}
 else if(m==33){vec4 g=fbmg(vR*vec3(14.,14.,3.),5,.6);a=mix(vec3(.028,.018,.012),vec3(.13,.085,.055),st(.35,.65,g.x));N=bump(N,g.yzw*vec3(1.,1.,.2),.35);r=.8;float w=st(.52,.60,fbm(vR*3.,4,.6)+G.x*.12)*(1.-uModo.w)*step(.01,abs(vT.x-.123));a=mix(a,vec3(.75,.82,.92),w);}
 else if(m==34){vec4 g=fbmg(vR*9.,4,.65);N=bump(N,g.yzw,.30);float w=st(.05,.42,G.z+1.3*(fbm(vR*4.,3,.6)-.5))*(1.-st(.1,.6,uModo.w));a=mix(mix(vec3(.006,.026,.014),vec3(.030,.085,.022),st(.35,.65,g.x)),vec3(.60,.74,.93),w);r=.7;}
 else if(m==36){a=vT;r=.45;tr=1.;ss=.3;}
 else if(m==17){float n=fbm(vR*34.,4,.6),fib=fbm(vec3(vR.x*150.+vR.z*60.,vR.y*150.,vR.z*26.),3,.55);a=vT*(.62+.55*n+.30*fib);r=.20;co=1.;cr=.05;ss=.55;if(far<1.){N=bump(N,fbmg(vR*95.,3,.55).yzw*.010,1.-far);}e=vT*.07;}
 else if(m==16){a=vT*(.88+.24*fbm(vR*60.,3,.55));r=.40;co=.35;cr=.12;if(far<1.){N=bump(N,fbmg(vR*140.,3,.55).yzw*.012,1.-far);}}
 else if(m==42){float n=fbm(vR*13.,5,.62),n2=fbm(vR*31.+7.,4,.6),az=st(.40,.60,fbm(vR*7.5+3.,4,.55));vec3 q=vR*34.;float v0=voro(q);vec3 vg=vec3(voro(q+vec3(.2,0,0)),voro(q+vec3(0,.2,0)),voro(q+vec3(0,0,.2)))-v0;
  vec3 rj=mix(vec3(.050,.001,.006),vec3(.34,.008,.030),st(.32,.68,n)),bl=mix(vec3(.012,.045,.17),vec3(.10,.36,.66),st(.32,.68,n));a=mix(rj,bl,az);a=mix(a,mix(vec3(.52,.05,.12),vec3(.28,.60,.85),az),st(.56,.66,n2));a=mix(a,a*.12,(1.-st(.05,.22,v0))*.7);a=mix(a,vec3(.68,.80,.95),st(.64,.76,fbm(vR*55.,3,.6))*.6);N=bump(N,vg,.55*(1.-far*.6));r=mix(.10,.36,v0);co=.85;cr=.04;ss=.6;e=mix(vec3(.014,.0003,.001),vec3(.002,.016,.045),az);}
 else if(m==40||m==41){vec4 q=texture(uFoto,vec3(vT.xy,float(m-40)));a=q.rgb;r=.35;co=.4;if(vT.z>.5){vec2 d=vT.xy*2.-1.;if(dot(d,d)>1.)discard;e=q.rgb*vT.z;a=vec3(0);}}
 if(hie>0.&&(m>=10&&m<=12||m==16)){float n=fbm(vR*5.,4,.6),k=smoothstep(0.,.14,hie*1.55-vR.z*.55-n*.75);vec3 q=vR*26.;float v0=voro(q);vec3 vg=vec3(voro(q+vec3(.2,0,0)),voro(q+vec3(0,.2,0)),voro(q+vec3(0,0,.2)))-v0;float bo=k*(1.-k)*4.;
  a=mix(a,mix(a*vec3(.35,.55,.75),vec3(.36,.68,.96),.20+.55*st(.35,.75,n+G.z*.22)+.25*st(.45,.7,v0)),k*(m==11?.55:.92));a+=bo*vec3(.35,.5,.6);N=bump(N,vg,.45*k*(1.-far*.6));r=mix(r,.10+.35*v0,k);co=mix(co,1.,k);e+=vec3(.015,.045,.085)*k+bo*vec3(.05,.12,.2);}
 if(m==20){vec3 q=vR;e=mix(uFog,vT,st(0.,.55,vW.z/max(vM.y,.1)));}
 else if(m==30||m==31){vec3 P=vW;float w=max(length(uEye-P)*.0012,.0);float pu=m==31?1.:1.-st(.49,.57,fbm(P*.42,5,.55)+.16*exp(-dot(P.xy-vec2(.2,-1.9),P.xy-vec2(.2,-1.9))*.45));float fd=exp(-length(uEye.xy-P.xy)/14.);
  float mu=fbm(P*6.,7,.65);a=mix(mix(vec3(.010,.014,.022),vec3(.050,.052,.060),st(.3,.7,mu)),vec3(.004,.010,.022),pu);r=mix(mix(.16,.42,st(.35,.65,fbm(P*9.,5,.55))),.035,pu);
  vec3 g=vec3(0);if(fd>.02)for(int l=0;l<2;l++){float sc=l==0?2.6:4.1,sp=l==0?1.35:1.75;vec2 q=P.xy*sc,c=floor(q);float bd=9.;vec2 bv=vec2(0);float bh=0.;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){vec2 o=c+vec2(i,j);vec2 h=h22(o+float(l)*17.);vec2 d=q-(o+.15+.7*h);float D=dot(d,d);if(D<bd){bd=D;bv=d;bh=h21(o+3.3);}}
   float D=sqrt(bd),ph=fract(uT*sp+bh),x=(D-ph*.62)/.045;float H=exp(-x*x)*(1.-ph);g.xy+=bv/max(D,1e-3)*(-2.*x/.045)*H*sc*.35;}
  g+=fbmg(vec3(P.xy*3.2,P.z+uT),3,.55).yzw*3.2*.55;g+=(1.-pu)*fbmg(P*14.,6,.7).yzw*14.*2.6; g.z=0.;N=normalize(vec3(-g.xy*.0165*fd,1.));a*=mix(2.6,1.,pu);ss=0.;tr=-1.-pu;}
 oN=vec4(N,r);oA=vec4(a,me);oE=vec4(e,(m==20||(m>=40&&vT.z>.5))?1.:0.);oP=vec4(ss,co,m>=20?1.:vM.y*mix(1.,mix(.16,1.,smoothstep(.0,1.05,vW.z)),cro),tr);oG=vec4(G,cr);}'''
PLENO='#version 430\nout vec2 uv;void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=p;gl_Position=vec4(p*2.-1.,0,1);}'
LUZ_F=COMUN+'''
in vec2 uv;out vec4 o; uniform sampler2D gN,gA,gE,gP,gG,gD,uEnv,uRef; uniform sampler2DShadow uS0,uS1,uS2,uS3;
uniform mat4 uIVP,uVPm,uL[4];uniform vec3 uEye;uniform float uMir,uFogD,uSeed,uAmb;uniform int uNL;uniform vec4 uLP[8],uLC[8],uLD[8],uLU[8];uniform sampler2D uSky;uniform mat4 uSVP;    // LP pos,size  LC colour*power/4,shadow slot  LD direction,glossy
vec3 env(vec3 d,float l){return textureLod(uEnv,vec2(atan(d.y,d.x)/(2.*PI)+.5,acos(clamp(d.z,-1.,1.))/PI),l).rgb;}
float D(float n,float a){float a2=a*a,q=n*n*(a2-1.)+1.;return a2/(PI*q*q);}
float Vi(float nl,float nv,float a){float k=a*.5+.06;return .25/((nl*(1.-k)+k)*(nv*(1.-k)+k));}
float som(int i,vec3 P,vec3 N,vec2 j){vec4 q=uL[i]*vec4(P+N*.012,1);if(q.w<=0.)return 1.;vec3 c=q.xyz/q.w*.5+.5;if(any(lessThan(c.xy,vec2(.004)))||any(greaterThan(c.xy,vec2(.996))))return 1.;c.xy+=j*.0011;c.z-=.00004;return i==0?texture(uS0,c):i==1?texture(uS1,c):i==2?texture(uS2,c):texture(uS3,c);}
float gf(float x){return x/sqrt(1.+x*x*.9)*step(0.,1.)*.5;}
float er(float x){float a=abs(x),k=1./(1.+.3275911*a);float y=1.-(((((1.061405429*k-1.453152027)*k)+1.421413741)*k-.284496736)*k+.254829592)*k*exp(-a*a);return x<0.?-y:y;}
float lamp(int i,vec3 P,vec3 R,float a){vec3 n=uLD[i].xyz;float c=-dot(R,n);if(c<.03)return 0.;float t=dot(P-uLP[i].xyz,n)/c;if(t<=0.)return 0.;vec3 h=P+R*t-uLP[i].xyz,U=uLU[i].xyz;float x=dot(h,U),y=dot(h,cross(n,U)),k=1./(2.*max(a,.004)*t/sqrt(c)),e=uLP[i].w*.5;return .25*(er((e-x)*k)+er((e+x)*k))*(er((e-y)*k)+er((e+y)*k))/(uLP[i].w*uLP[i].w);}
void main(){ float z=texture(gD,uv).r;vec4 w=uIVP*vec4(uv*2.-1.,z*2.-1.,1);vec3 P=w.xyz/w.w,ey=uEye;if(uMir>.5){P.z=-P.z;ey.z=-ey.z;}vec3 V=normalize(ey-P);
 if(z>=1.){if(uMir>.5){vec3 q=env(normalize(-V),0.);for(int i=0;i<uNL;i++)if(uLD[i].w>.5)q+=uLC[i].rgb*lamp(i,ey,-V,.004);o=vec4(min(q,vec3(12)),1);return;}vec4 k=uSVP*vec4(-V,0);o=vec4(texture(uSky,k.xy/k.w*.5+.5).rgb,1);return;}
 vec4 n4=texture(gN,uv),a4=texture(gA,uv),e4=texture(gE,uv),p4=texture(gP,uv),g4=texture(gG,uv);if(e4.a>.5){o=vec4(e4.rgb,1);return;}
 vec3 N=normalize(n4.xyz),G=normalize(g4.xyz),alb=a4.rgb;float r=max(n4.w,.03),me=a4.a,ss=p4.x,co=p4.y,ao=p4.z,cr=g4.w;bool ag=p4.w<-.5;float tr=max(p4.w,0.);if(dot(N,V)<0.)N=normalize(N-V*dot(N,V)*1.01);
 float nv=max(dot(N,V),.02),gv=max(dot(G,V),.02),dist=distance(ey,P);vec2 rn=h22(gl_FragCoord.xy+uSeed*vec2(17.3,9.1));vec2 jd=sqrt(rn.x)*vec2(cos(rn.y*6.283),sin(rn.y*6.283));
 if(uMir<.5&&dist<30.){float oc=0.;for(int i=0;i<5;i++){vec2 h=h22(rn*91.+float(i)*3.7+uSeed);float ph=h.x*6.283,ct=sqrt(h.y),s=sqrt(1.-h.y);vec3 t=normalize(abs(G.z)<.9?cross(G,vec3(0,0,1)):cross(G,vec3(1,0,0))),b=cross(G,t);float R=(.03+.30*fract(h.x*7.+h.y*3.))*(ag?1.5:.7);vec3 q=P+G*.006+(t*cos(ph)*s+b*sin(ph)*s+G*ct)*R;vec4 c=uVPm*vec4(q,1);vec3 k=c.xyz/c.w*.5+.5;if(any(lessThan(k.xy,vec2(0)))||any(greaterThan(k.xy,vec2(1))))continue;float zz=texture(gD,k.xy).r;vec4 ww=uIVP*vec4(k.xy*2.-1.,zz*2.-1.,1);float dd=distance(ey,ww.xyz/ww.w),dq=distance(ey,q);oc+=step(dd,dq-.004)*smoothstep(R*2.5,R*.5,dq-dd);}ao*=1.-oc/5.*.85;}
 vec3 F0=mix(vec3(.04),alb,me),dif=alb*(1.-me),L=e4.rgb;float a=r*r,ca=cr*cr;vec3 Rv=reflect(-V,N),Rg=reflect(-V,G);float fc=co*(.04+.96*pow(1.-gv,5.));
 for(int i=0;i<uNL;i++){vec3 l=uLP[i].xyz-P;float d2=dot(l,l),d=sqrt(d2);vec3 u=l/d;float sz=uLP[i].w*.5,cl=max(dot(-u,uLD[i].xyz),0.);if(cl<=0.)continue;vec3 E=uLC[i].rgb*cl/(d2+sz*sz*.4);int k=int(uLC[i].a);float sh=1.;if(k>=0)sh=som(k,P,G,jd);
  float nl=dot(N,u),gl=dot(G,u);if(ss>0.){vec3 wr=vec3(.42,.17,.12)*ss;vec3 q=clamp((vec3(mix(nl,gl,.5))+wr)/(1.+wr),0.,1.);q*=q*(1.-ss*.0)+(1.-q)*vec3(1.);vec3 s3=mix(vec3(sh),pow(vec3(sh),vec3(.55,1.,1.15)),ss);L+=dif*E*q*s3/PI*1.05;if(tr>0.)L+=dif*E*max(-nl,0.)*sh*.45/PI;}else L+=dif*E*max(nl,0.)*sh/PI;
  if(uLD[i].w<.5||sh<=0.||ag)continue;                                       // wide lights: nearest point of the lamp to the mirror ray
  float nh=smoothstep(-.02,.06,dot(G,u)+sz/d*.5);sh=mix(1.,sh,nh);L+=uLC[i].rgb*lamp(i,P,Rv,a)*sh*(F0+(max(vec3(1.-r),F0)-F0)*pow(1.-nv,5.));if(co>0.)L+=uLC[i].rgb*lamp(i,P,Rg,ca)*sh*fc;}
 vec3 irr=mix(vec3(.012,.012,.02),env(vec3(0,0,1),7.5)*1.5,N.z*.5+.5)*uAmb;L+=dif*irr*ao*(ss>0.?mix(vec3(1),vec3(1.25,1.,1.),ss):vec3(1));
 float ho=mix(1.,ao,.8);vec3 F=F0+(max(vec3(1.-r),F0)-F0)*pow(1.-nv,5.);
 if(ag){vec2 su=gl_FragCoord.xy/vec2(textureSize(gD,0));vec2 of=(N.xy)*vec2(.55,.95)*min(1.,2.5/dist);float pu=-p4.w-1.;vec3 rf=textureLod(uRef,clamp(vec2(su.x+of.x+jd.x*r*.12,su.y+of.y+jd.y*r*.35),.001,.999),r*9.).rgb;vec3 sk=env(normalize(vec3(Rv.xy,abs(Rv.z)+.02)),1.+r*6.);float fr=.05+.95*pow(1.-nv,5.);fr=mix(fr*(1.-r*1.1),fr,pu);L+=mix(sk*.25+rf*.45,rf,pu)*fr*mix(ao,1.,.6);}
 else{L+=env(Rv,1.+r*7.)*F*ho*smoothstep(-.35,.25,Rv.z);if(co>0.)L+=env(Rg,1.+cr*7.)*fc*ho*smoothstep(-.35,.25,Rg.z);}
 float fg=1.-exp(-dist/uFogD);L=mix(L,uFog,fg);o=vec4(min(L,vec3(12)),1);}'''
ADI_V='#version 430\nin vec3 p;in vec4 c;in vec3 n;uniform mat4 uVP;uniform float uMir;out vec4 vC;out vec3 vN,vW;void main(){vec3 P=p;if(uMir>.5)P.z=-P.z;vC=c;vN=n;vW=P;gl_Position=uVP*vec4(P,1);}'
ADI_F='#version 430\nin vec4 vC;in vec3 vN,vW;uniform vec3 uEye;out vec4 o;void main(){float a=1.;vec3 c=vC.rgb;if(vC.a>1.5){float f=abs(dot(normalize(vN),normalize(uEye-vW)));c*=pow(f,2.2);a=0.;}else a=vC.a;o=vec4(c,a);}'
TONO_F='''#version 430
in vec2 uv;out vec4 o;uniform sampler2D uX;uniform sampler3D uLut;uniform float uN,uExp,uSat;
void main(){vec3 c=texture(uX,uv).rgb/uN*uExp;c=clamp((log2(max(c,1e-6))+12.5)/17.,0.,1.);c=texture(uLut,c*(63./64.)+.5/64.).rgb;float l=dot(c,vec3(.2126,.7152,.0722));o=vec4(clamp(l+(c-l)*uSat,0.,1.),1);}'''
CAL_F='#version 430\nin vec2 uv;out vec4 o;uniform sampler2D uX;void main(){vec3 s=vec3(0);vec2 t=1./vec2(textureSize(uX,0));for(int i=-1;i<2;i+=2)for(int j=-1;j<2;j+=2){vec3 x=texture(uX,uv+vec2(i,j)*t).rgb,y=pow(x,vec3(2.2));float h=clamp((max(x.r,max(x.g,x.b))-.8)/.2,0.,1.)*clamp((x.r-x.b+.02)*5.,0.,1.),b=clamp((x.b-.8)/.2,0.,1.)*clamp((x.b-x.r)*4.,0.,1.);s+=y*(h+b*.7);}o=vec4(s*.25,1);}'
BLUR_F='#version 430\nin vec2 uv;out vec4 o;uniform sampler2D uX;uniform vec2 uD;uniform float uSg;void main(){vec3 s=vec3(0);float w=0.;int n=int(ceil(uSg*3.));vec2 t=uD/vec2(textureSize(uX,0));for(int i=-n;i<=n;i++){float k=exp(-.5*float(i*i)/(uSg*uSg));s+=k*texture(uX,uv+float(i)*t).rgb;w+=k;}o=vec4(s/w,1);}'
FIN_F='''#version 430
in vec2 uv;out vec4 o;uniform sampler2D uX,uB0,uB1,uB2,uTx;uniform float uSeed,uFlash;uniform vec4 uTr;uniform vec3 uTint;
float h(vec2 p){p=fract(p*vec2(443.897,441.423));p+=dot(p,p.yx+19.19+uSeed);return fract((p.x+p.y)*p.x);}
float gn(vec2 p){return (h(p)+h(p+.37)+h(p+.71)+h(p+1.13)-2.)*1.732;}
void main(){vec2 q=vec2(uv.x,uv.y);vec3 x=texture(uX,q).rgb,y=pow(x,vec3(2.2));vec3 g=.40*texture(uB0,q).rgb+.42*texture(uB1,q).rgb+.55*texture(uB2,q).rgb;y+=g*vec3(1.12,.92,.70)*.5;y=mix(y,.8+.2*tanh((y-.8)/.55),step(.8,y));x=pow(clamp(y,0.,1.),vec3(1./2.2));
 float l=dot(x,vec3(.299,.587,.114));x=l+(x-l)*1.2;vec2 px=gl_FragCoord.xy;x+=(gn(px)*.6+gn(px+vec2(1,0))*.2+gn(px+vec2(0,1))*.2)*.010;vec2 v=(uv-.5)*vec2(1.5,1.35);x*=1.-.16*dot(v,v);x=mix(x,uTint,uFlash);
 if(uTr.z>0.){vec2 t=(vec2(uv.x,1.-uv.y)-uTr.xy)/uTr.zw;if(all(greaterThanEqual(t,vec2(0)))&&all(lessThanEqual(t,vec2(1)))){vec4 c=texture(uTx,t);x=mix(x,c.rgb,c.a);}}o=vec4(clamp(x,0.,1.),1);}'''
Y_F='#version 430\nin vec2 uv;out float o;uniform sampler2D uX;void main(){vec3 c=texelFetch(uX,ivec2(gl_FragCoord.x,textureSize(uX,0).y-1-int(gl_FragCoord.y)),0).rgb;o=(16.+219.*dot(c,vec3(.2126,.7152,.0722)))/255.;}'
C_F='#version 430\nin vec2 uv;out vec2 o;uniform sampler2D uX;void main(){vec3 c=texture(uX,vec2(uv.x,1.-uv.y)).rgb;float y=dot(c,vec3(.2126,.7152,.0722));o=(128.+224.*vec2((c.b-y)/1.8556,(c.r-y)/1.5748))/255.;}'
