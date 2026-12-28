shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Single stones. COLOR.r/.b = random numbers of the stone, COLOR.g = 0 joint .. 1 face.
// Layers: own piece of scan -> earth in the joint -> damp from below -> streaks -> soot above flames -> dust on top -> wear on edges
uniform sampler2D a_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D a_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D b_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D b_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D grime_d:source_color,filter_linear_mipmap,repeat_enable; uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable;
uniform vec3 tone_a=vec3(.30,.315,.325); uniform vec3 tone_b=vec3(.335,.315,.285); uniform vec3 tone_c=vec3(.205,.225,.245);
uniform float scale_m=1.5; uniform float damp=.8; uniform float damp_h=1.0; uniform float dust=.5; uniform float moss=.0; uniform float along=0.; uniform float metal=0.; uniform float feet=0.;
uniform vec4 soot[12]; uniform int soot_n=0;
varying vec3 wp; varying vec3 wn;
#include "gi.gdshaderinc"
void vertex(){ wp=VERTEX; wn=NORMAL; }
vec3 un(vec3 n){ return n*2.-1.; }
void fragment(){
	vec3 n=normalize(wn); float id=COLOR.r,id2=COLOR.b,g=COLOR.g; vec3 q=wp+vec3(id*17.,id2*31.,id*7.+id2*5.); vec3 an=abs(n); vec2 uv; vec3 tx,ty;
	if(an.y>an.x&&an.y>an.z){ uv=q.xz; tx=vec3(1,0,0); ty=vec3(0,0,-1); } else if(an.x>an.z){ uv=vec2(q.z,-q.y); tx=vec3(0,0,1); ty=vec3(0,1,0); } else { uv=vec2(q.x,-q.y); tx=vec3(1,0,0); ty=vec3(0,1,0); }
	if(along<.5&&id2>.5){ uv=vec2(uv.y,-uv.x); vec3 t=tx; tx=-ty; ty=t; }
	if(along>.5){ uv=vec2(uv.y,uv.x); vec3 t=tx; tx=ty; ty=t; }
	uv/=scale_m; float k=step(.62,fract(id*7.3)); vec3 ca=texture(a_d,uv).rgb,cb=texture(b_d,uv).rgb; vec3 c=mix(ca,cb,k); vec3 nm=un(mix(texture(a_n,uv).rgb,texture(b_n,uv).rgb,k)); vec3 cf=texture(a_d,uv*4.3).rgb; vec3 nf=un(texture(a_n,uv*4.3).rgb);
	float near=1.-smoothstep(2.5,7.,length(VERTEX)); float l=dot(c,vec3(.33)); float lf=dot(cf,vec3(.33));
	float n1=texture(noise_t,wp.xz*.07+wp.yy*.053).r,n2=texture(noise_t,(wp.xz+wp.yy*.8)*.21).g,n3=texture(noise_t,(wp.zx-wp.yy*.6)*.77).b;
	vec3 tone=mix(tone_a,tone_b,smoothstep(.55,.9,id)); tone=mix(tone,tone_c,smoothstep(.72,.95,id2)); tone*=mix(.80,1.16,fract(id*3.7+id2*5.1));
	float rel=smoothstep(.12,.62,l); vec3 col=along>.5? c*tone*2.6 : tone*mix(.55,1.38,rel); col*=mix(1.,mix(.72,1.22,smoothstep(.15,.6,lf)),near*.8);
	vec3 gr=texture(grime_d,vec2(wp.x+wp.z,-wp.y)*.21).rgb; float gl=dot(gr,vec3(.33)); col*=mix(1.,mix(.55,1.10,smoothstep(.12,.42,gl)),.65*(1.-an.y));
	float rough=mix(.80,.96,rel); float open=cave_open(wp+n*.6);
	// wear: edges knocked pale; feet polish the middle of the way
	float ed=smoothstep(.52,.72,g)*(1.-smoothstep(.80,.97,g)); col*=1.+ed*.38*n2; 
	// earth and shadow in the joint
	float jo=smoothstep(.05,.55,g); col=mix(vec3(.052,.046,.038)*mix(.7,1.3,n3),col,jo);
	// damp from the ground, and down from above
	float w1=smoothstep(damp_h,.02,wp.y+(n1-.5)*1.1+(n2-.5)*.4)*damp; float st=smoothstep(.55,.72,texture(noise_t,vec2((wp.x+wp.z)*.13,wp.y*.018)).g)*(1.-an.y)*damp; float pud=an.y>.5&&n.y>0.? smoothstep(.50,.62,n1*.6+n2*.4)*damp:0.; float wet=clamp(max(max(w1*.75,st*.62),pud),0.,1.); wet*=mix(1.,.75,rel);
	col*=mix(1.,.50,wet); rough=mix(rough,mix(.42,.20,pud),wet); col=mix(col,col*vec3(.72,1.02,.80),st*.45*open+w1*.22);
	// soot
	float so=0.; for(int i=0;i<soot_n;i++){ vec3 d=wp-soot[i].xyz; float h=d.y; float r=length(d.xz)/(soot[i].w*(.45+.55*max(h,0.))); so=max(so,exp(-r*r)*smoothstep(-.25,.35,h)*exp(-max(h,0.)*.42/soot[i].w)); } so*=mix(.6,1.15,n2); col*=mix(1.,.20,clamp(so,0.,1.)); rough=mix(rough,.95,so);
	// dust and moss on what looks up
	float up=smoothstep(.45,.9,n.y); float du=up*dust*smoothstep(.30,.62,n2*.5+n1*.5+(1.-g)*.3)*(1.-wet)*(1.-feet*.6); col=mix(col,vec3(.235,.215,.185)*mix(.75,1.15,n3),du*.72); rough=mix(rough,1.,du);
	float mo=moss*smoothstep(.42,.62,n2*.55+n1*.35+up*.22+(1.-g)*.18+w1*.12)*smoothstep(.03,.3,open); vec3 mc=mix(vec3(.050,.066,.022),vec3(.120,.125,.040),n3); col=mix(col,mc*mix(.6,1.3,lf*2.),mo*.88); rough=mix(rough,.95,mo);
	vec3 bump=tx*nm.x+ty*nm.y; bump+=(tx*nf.x+ty*nf.y)*near*.55; vec3 N=normalize(n+bump*mix(1.05,.35,pud*wet)*(1.-mo*.5)); NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz);
	ALBEDO=mix(col,vec3(.16,.13,.115)*mix(.5,1.3,rel),metal); ROUGHNESS=mix(clamp(rough,.12,1.),.62,metal); SPECULAR=.45; METALLIC=metal*.35;
	vec3 V=normalize(wp-CAMERA_POSITION_WORLD); float ao=mix(.30,1.,smoothstep(.0,.8,g))*mix(.72,1.,rel);
	EMISSION=ALBEDO*gi(wp,N,n)*ao+gi_spec(wp,V,N,ROUGHNESS,.045)*ao; }
