shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Painted boards of the hidden base: stone.gdshader plus old paint that comes off along the grain. id<.5 green, else mustard, id2>.8 bare.
// Single stones. UV = metres on the stone's own face. COLOR.r/.b = random numbers of the stone, COLOR.g = 0 joint .. 1 face.
// Layers: own piece of scan -> earth in the joint -> damp from below -> streaks -> soot above flames -> dust on top -> wear in places
uniform sampler2D a_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D a_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D b_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D b_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D grime_d:source_color,filter_linear_mipmap,repeat_enable; uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable;
uniform vec3 tone_a=vec3(.30,.31,.315); uniform vec3 tone_b=vec3(.32,.31,.29); uniform vec3 tone_c=vec3(.21,.225,.24);
uniform float scale_m=1.5; uniform float damp=.8; uniform float damp_h=1.0; uniform float dust=.5; uniform float moss=.0; uniform float along=0.; uniform float metal=0.; uniform float feet=0.; uniform float bump_k=1.; uniform float own_colour=0.; uniform float ember=0.;
uniform int paint=0; // 1 night sky with stars, 2 red and gold in carving, 3 red ruled lines on lime, 4 red field
uniform vec3 paint_a=vec3(.085,.135,.080); uniform vec3 paint_b=vec3(.30,.195,.055); uniform float left_=.50; uniform float paint_k=1.; uniform vec4 paint_box=vec4(-999.,999.,-999.,999.); // x0,x1,z0,z1
uniform vec4 soot[12]; uniform int soot_n=0;
varying vec3 wp; varying vec3 wn;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); }
vec3 un(vec3 n){ return n*2.-1.; }
float star(vec2 p,float r){ float a=atan(p.y,p.x); float d=length(p); float k=abs(cos(a*4.)); return 1.-smoothstep(-.004,.004,d-r*mix(.34,1.,pow(k,3.))); }
// old paint: x = how much is left, rgb of it in pc. The ring where only the lime ground is left comes back in lim
float old_paint(vec2 u,float g,float n1,float n2,float n3,float lf,inout vec3 pc,out float lim){
	float w=n1*.45+n2*.35+n3*.20; float left=0.; pc=vec3(0.); lim=0.;
	if(paint==1){ left=w+.075; pc=mix(vec3(.022,.070,.135),vec3(.040,.115,.165),n3); vec2 q=u/.46; vec2 c=floor(q); vec2 j=fract(sin(c*vec2(127.1,311.7)+c.yx*vec2(269.5,183.3))*43758.5)-.5; float s=star((q-c-.5-j*.22)*.46,.062+.02*j.x); pc=mix(pc,vec3(.52,.34,.10)*mix(.7,1.2,n3),s*step(.30,fract(j.x*9.+.5)+.25)); }
	else if(paint==2){ float gr=smoothstep(.62,.30,g)*smoothstep(.02,.12,g); pc=vec3(.235,.050,.032)*mix(.6,1.25,n3); left=w*.5+gr*.36; float to=smoothstep(.78,.93,g)*smoothstep(.54,.64,n2*.6+n3*.4); if(to>.02){ pc=mix(pc,vec3(.47,.31,.10),to); left=max(left,to*.75); } }
	else if(paint==3){ vec2 q=vec2(u.x/.86+.5*mod(floor(u.y/.40),2.),u.y/.40); vec2 e=abs(fract(q)-.5); float ln=max(smoothstep(.5-.022,.5-.012,e.x),smoothstep(.5-.045,.5-.026,e.y)); pc=vec3(.26,.085,.045); left=ln*(.30+w*.44); float bd=smoothstep(.012,.0,abs(abs(u.y+1.16)-.05)-.022); if(bd>.1){ pc=mix(pc,vec3(.33,.20,.06),.3); left=max(left,bd*(.33+w*.44)); } }
	else if(paint==4){ left=w+.025; pc=mix(vec3(.150,.040,.030),vec3(.200,.070,.042),n3); }
	pc=mix(vec3(dot(pc,vec3(.33))),pc,paint==1?1.:.80); float br=(lf-.35)*.30; float m=smoothstep(.545,.585,left+br); lim=paint==2||paint==3?0.:smoothstep(.49,.52,left+br)*(1.-m); return m; }
void fragment(){
	vec3 n=normalize(wn); float id=COLOR.r,id2=COLOR.b,g=COLOR.g; vec3 an=abs(n); vec2 uv0=UV;
	// the frame of the uv on this surface
	vec3 dx=dFdx(wp),dy=dFdy(wp); vec2 ux=dFdx(uv0),uy=dFdy(uv0); vec3 px=cross(dy,n),py=cross(n,dx); vec3 tx=px*ux.x+py*uy.x,ty=px*ux.y+py*uy.y; float im=inversesqrt(max(max(dot(tx,tx),dot(ty,ty)),1e-12)); tx*=im; ty*=im;
	vec2 uv=uv0+vec2(id*17.+id2*3.,id2*31.); if(along>.5||id2>.5){ uv=vec2(uv.y,-uv.x); vec3 t=tx; tx=-ty; ty=t; } uv/=scale_m;
	float dist=length(VERTEX); float near=1.-smoothstep(3.,8.,dist); float k=step(.62,fract(id*7.3)); vec3 c=mix(texture(a_d,uv).rgb,texture(b_d,uv).rgb,k); vec3 nm=un(mix(texture(a_n,uv).rgb,texture(b_n,uv).rgb,k)); vec3 nf=vec3(0.); float lf=.35;
	if(near>.0){ lf=dot(texture(a_d,uv*4.3).rgb,vec3(.33)); nf=un(texture(a_n,uv*4.3).rgb); }
	float l=dot(c,vec3(.33));
	float n1=texture(noise_t,wp.xz*.07+wp.yy*.053).r,n2=texture(noise_t,(wp.xz+wp.yy*.8)*.21).g,n3=texture(noise_t,(wp.zx-wp.yy*.6)*.77).b;
	vec3 tone=mix(tone_a,tone_b,smoothstep(.55,.9,id)); tone=mix(tone,tone_c,smoothstep(.72,.95,id2)); tone*=mix(.74,1.18,fract(id*3.7+id2*5.1));
	float rel=smoothstep(.12,.62,l); vec3 col=tone*mix(.50,1.40,rel); col=mix(col,c*tone*2.6,max(along,own_colour)); col*=mix(1.,mix(.70,1.25,smoothstep(.15,.6,lf)),near*.8);
	float fl_=texture(noise_t,uv0*vec2(1.9,.34)+id*7.).g*.55+n3*.25+lf*.35; float pk_=step(id2,.8)*smoothstep(left_-.10,left_+.02,fl_)*smoothstep(.30,.62,g); vec3 pc_=mix(paint_b,paint_a,step(id,.5))*mix(.72,1.22,rel)*mix(.86,1.12,fract(id*9.3)); col=mix(col,pc_,pk_*.93); col*=1.-.35*pk_*smoothstep(left_+.05,left_-.03,fl_);
	float gl=dot(texture(grime_d,vec2(wp.x+wp.z,-wp.y)*.21).rgb,vec3(.33)); col*=mix(1.,mix(.50,1.12,smoothstep(.12,.42,gl)),.7*(1.-an.y));
	float rough=mix(.80,.96,rel); float open=cave_open(wp+n*.6);
	float ed=smoothstep(.50,.70,g)*(1.-smoothstep(.80,.97,g)); col*=1.+ed*.30*smoothstep(.52,.70,n3*.6+n2*.4);
	float jo=smoothstep(.05,.50,g); col=mix(vec3(.058,.052,.044)*mix(.7,1.3,n3),col,jo);
	float pm=0.; float gild=0.; if(paint>0&&wp.x>paint_box.x&&wp.x<paint_box.y&&wp.z>paint_box.z&&wp.z<paint_box.w){ vec3 pc; float lim; float ed2=min(min(wp.x-paint_box.x,paint_box.y-wp.x),min(wp.z-paint_box.z,paint_box.w-wp.z)); float fd=smoothstep(.0,.5,ed2); pm=old_paint(uv0,g,mix(.2,n1,fd),mix(.25,n2,fd),n3,lf,pc,lim)*paint_k; col=mix(col,vec3(.33,.31,.265)*mix(.7,1.1,rel),lim*.8); col=mix(col,pc*mix(.72,1.22,rel)*mix(.8,1.15,smoothstep(.15,.6,lf)),pm*.92); rough=mix(rough,.78,pm); gild=pm*smoothstep(.17,.26,pc.g)*float(paint==1||paint==2); rough=mix(rough,.34,gild); }
	float w1=smoothstep(damp_h,.02,wp.y+(n1-.5)*1.1+(n2-.5)*.4)*damp; float st=smoothstep(.55,.72,texture(noise_t,vec2((wp.x+wp.z)*.13,wp.y*.018)).g)*(1.-an.y)*damp; float pud=n.y>.5? smoothstep(.52,.62,n1*.6+n2*.4)*damp:0.; float wet=clamp(max(max(w1*.75,st*.62),pud),0.,1.); wet*=mix(1.,.72,rel);
	col*=mix(1.,.50,wet); rough=mix(rough,mix(.42,.17,pud),wet); col=mix(col,col*vec3(.72,1.02,.82),st*.45*open+w1*.25);
	float so=0.; for(int i=0;i<soot_n;i++){ vec3 d=wp-soot[i].xyz; float h=d.y; float r=length(d.xz)/(soot[i].w*(.45+.55*max(h,0.))); so=max(so,exp(-r*r)*smoothstep(-.25,.35,h)*exp(-max(h,0.)*.42/soot[i].w)); } so=clamp(so*mix(.6,1.15,n2),0.,1.); col*=mix(1.,.16,so); rough=mix(rough,.95,so);
	float up=smoothstep(.45,.9,n.y); float du=up*dust*smoothstep(.30,.62,n2*.5+n1*.5+(1.-g)*.3)*(1.-wet)*(1.-feet*.6); col=mix(col,vec3(.225,.215,.195)*mix(.7,1.15,n3),du*.72); rough=mix(rough,1.,du);
	float mo=moss*smoothstep(.46,.60,n2*.5+n3*.18+n1*.22+up*.24+(1.-g)*.22+w1*.10)*smoothstep(.03,.3,open); vec3 mc=mix(vec3(.040,.052,.018),vec3(.115,.120,.042),n3*lf*2.2); col=mix(col,mc,mo*.90); rough=mix(rough,.96,mo);
	vec3 bump=tx*nm.x+ty*nm.y+(tx*nf.x+ty*nf.y)*near*mix(.55,1.1,mo); vec3 N=normalize(n+bump*bump_k*mix(1.05,.30,pud*wet)); NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz);
	ALBEDO=mix(col,vec3(.15,.125,.11)*mix(.45,1.4,rel),metal); ROUGHNESS=mix(clamp(rough,.12,1.),.58,metal); SPECULAR=.45; METALLIC=max(metal*.35,gild*.65);
	vec3 V=normalize(wp-CAMERA_POSITION_WORLD); float ao=mix(.28,1.,smoothstep(.0,.8,g))*mix(.72,1.,rel);
	EMISSION=ALBEDO*gi(wp,N,n)*ao+gi_spec(wp,V,N,ROUGHNESS,.045)*ao*mix(.35,1.,wet);
	if(ember>.5){ float e=smoothstep(.35,.75,texture(noise_t,uv0*3.+vec2(TIME*.05,id*9.)).r)*step(.35,id2); EMISSION=vec3(3.2,.62,.07)*e*(.7+.3*sin(TIME*2.+id*40.)); ALBEDO=vec3(.03); } }
