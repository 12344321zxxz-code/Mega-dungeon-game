shader_type spatial;
render_mode blend_mix,depth_draw_never,cull_disabled,diffuse_burley,specular_schlick_ggx,shadows_disabled;
// Still water for a weak graphics card. The mesh knows its depth (COLOR.r*6 m), so no second look at the screen is needed.
// COLOR.g = distance to the place where water falls in, COLOR.b = weed near the shore. The mirror is worked out: two canyon walls and the sky.
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; uniform float hot=0.; uniform vec3 fall=vec3(67.2,0.,21.2); uniform float reach=9.; uniform vec3 dome=vec3(0.,-99.,0.); uniform float murk=1.; uniform float mirror=1.; uniform float own=0.; uniform float calm=0.;
uniform vec3 thin:source_color=vec3(.36,.56,.44); uniform vec3 deep:source_color=vec3(.045,.225,.235);
varying vec3 wp; varying float dep; varying float fd; varying float weed;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; dep=COLOR.r*6.; fd=COLOR.g*reach; weed=COLOR.b; NORMAL=vec3(0.,1.,0.); }
float h(vec2 p){ float t=TIME; return texture(noise_t,p*.085+vec2(t*.011,t*.007)).r*.55+texture(noise_t,p*.23+vec2(-t*.021,t*.017)).g*.30+texture(noise_t,p*.71+vec2(t*.05,-t*.03)).b*.15; }
vec3 wall(vec3 p,vec3 r,vec3 sky,out float hit){ // slopes of the canyon: north z=21, south z=74, west x=27, all leaning back by 1 in 2.15
	hit=0.; float t=1e5; float s=0.; float d; float n;
	d=r.z+r.y/2.15; if(d<-.02){ n=(21.-p.y/2.15-p.z)/d; if(n>0.&&n<t){ t=n; s=1.; } }
	d=r.z-r.y/2.15; if(d>.02){ n=(74.+p.y/2.15-p.z)/d; if(n>0.&&n<t){ t=n; s=2.; } }
	d=r.x+r.y/2.15; if(d<-.02){ n=(27.-p.y/2.15-p.x)/d; if(n>0.&&n<t){ t=n; s=3.; } }
	if(s<.5) return sky; vec3 q=p+r*t; float top=57.+10.*texture(noise_t,vec2(q.x+q.z,.3)*.011).r; hit=1.-smoothstep(top-3.,top+1.,q.y); if(hit<.01) return sky;
	vec2 a=(s>2.5?q.zy:q.xy); float k=texture(noise_t,a*.021).r*.6+texture(noise_t,a*vec2(.09,.035)).g*.5; vec3 rock=mix(vec3(.13,.14,.14),vec3(.34,.335,.30),smoothstep(.30,.75,k)); float tree=smoothstep(9.,2.,q.y)*step(s,2.5); rock=mix(rock,vec3(.05,.065,.025),tree*.7);
	float sun=s<1.5?.62:s>2.5?.30*smoothstep(12.,30.,q.y):0.; vec3 l=gi(clamp(q,gi_lo+1.,gi_lo+gi_size-1.),vec3(0.,.3,s<1.5?.9:-.9),vec3(0.,1.,s<1.5?2.:-2.)); return mix(sky,rock*(l+vec3(1.15,1.,.80)*sun*smoothstep(.35,.6,k+.15)),hit); }
void fragment(){
	vec3 v=normalize(wp-CAMERA_POSITION_WORLD); float dist=length(VERTEX); float e=.11; float far=1.-smoothstep(9.,45.,dist)*.75; vec2 p=wp.xz; 
	vec2 fv=p-fall.xz; float fl=max(length(fv),.2); vec2 fn=fv/fl; float churn=exp(-fl*.42)*(1.-hot); p+=fn*(-TIME*.55)*churn;
	float a=h(p),b=h(p+vec2(e,0.)),c=h(p+vec2(0.,e)); vec2 g=vec2(b-a,c-a)/e*(.32+1.5*churn+hot*.35)*far*(1.-calm*.72); g+=fn*cos(fl*6.2-TIME*4.6+a*7.)*(.13*exp(-fl*.30))*far*(1.-hot)*(1.-calm); vec3 n=normalize(vec3(-g.x,1.,-g.y));
	bool under=!FRONT_FACING; if(under) n=-n;
	float cosv=clamp(dot(-v,n),0.,1.); float f=.02+.98*pow(1.-cosv,5.); vec3 r=reflect(v,n); r.y=abs(r.y);
	vec3 sky=mix(vec3(.60,.70,.80),vec3(.26,.42,.66),smoothstep(.0,.6,r.y))*1.05; float cl=smoothstep(.52,.70,texture(noise_t,r.xz/(r.y+.25)*.09+.2).r); sky=mix(sky,vec3(.95,.93,.90),cl*.6); float hit; vec3 mir=hot>.5?gi(clamp(wp+r*2.4,gi_lo+1.,gi_lo+gi_size-1.),vec3(0.,1.,0.),vec3(0.))*vec3(.55,.50,.38)+vec3(.05,.045,.022)*smoothstep(.2,.9,r.y):wall(wp,normalize(r),sky,hit); 
	vec3 rl=refract(v,n,.75); float path=dep/max(-rl.y,.45); float clear_=exp(-path*mix(.62,.34,hot)*murk);
	vec3 L=gi(wp,vec3(0.,1.,0.),vec3(0.,1.,0.)); vec3 body=mix(deep,thin,exp(-dep*mix(1.05,.55,hot)));
	// weed that lies on the water, and foam
	float w1=texture(noise_t,wp.xz*.16+.1).r,w2=texture(noise_t,wp.xz*.93).g; float al=smoothstep(.60,.78,w1*.62+w2*.30+weed*.30)*smoothstep(.02,.16,dep)*(1.-hot)*(1.-churn)*step(.3,weed);
	vec2 fp=wp.xz-fn*TIME*.35; float fo=texture(noise_t,fp*.45).b*.6+texture(noise_t,fp*1.5+a).g*.5; float fz=texture(noise_t,wp.xz*2.7-fn*TIME*.5).r*.5+texture(noise_t,wp.xz*5.3+vec2(TIME*.3,-TIME*.4)).g*.5; float foam=smoothstep(.02,.34,(fo*.45+fz*.55-.5)*3.4+exp(-fl*fl*.22)*.42-.24)*(1.-hot)*(1.-calm)*(1.-smoothstep(3.,6.5,fl)*.9); foam=max(foam,smoothstep(.055,.0,dep-.015*a)*.35*smoothstep(.4,.6,w2));
	float alpha=1.-clear_*(1.-f*mirror); alpha*=smoothstep(.0,.06,dep+.01); vec3 em=body*L*(1.-clear_)*.9+body*own*(.6+.8*a)*(1.-clear_*.5);
	// far below: one mirror that nobody sees clearly
	vec3 dd=dome-wp; float tt=max(dot(dd,rl),0.); float off=length(dd-rl*tt); float gl=exp(-off*off*7.)*(.55+.45*sin(TIME*.6+a*9.)); em+=vec3(.55,.80,.85)*gl*.34;
	ALBEDO=mix(body*(1.-clear_)*.55,vec3(.085,.135,.028)*(.6+.9*w2),al); ALBEDO=mix(ALBEDO,mix(vec3(.26,.42,.42),vec3(.66,.74,.75),smoothstep(.36,.64,fz)),foam); em=mix(em,ALBEDO*L,max(al,foam)); em+=mir*f*mirror*(1.-max(al*.85,foam)); if(under){ em=mix(vec3(.10,.30,.27),vec3(.45,.70,.68),smoothstep(.62,.80,cosv)); ALBEDO=vec3(0.); alpha=.85; }
	EMISSION=em; ALPHA=clamp(max(alpha,max(al*.93,foam*.9)),0.,1.); ROUGHNESS=mix(.09,.8,max(al,foam)); SPECULAR=.45*mirror; NORMAL=normalize((VIEW_MATRIX*vec4(mix(n,vec3(0.,1.,0.),.25)*(under?-1.:1.),0.)).xyz); }
