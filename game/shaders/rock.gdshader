shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Rock, cave and ground of the canyon. World-projected scans, blended by slope and height.
uniform sampler2D rock_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D rock_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D rock_a:filter_linear_mipmap,repeat_enable;
uniform sampler2D lime_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D lime_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D grass_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D grass_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D dirt_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D dirt_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable;
varying vec3 wp; varying vec3 wn;
#include "gi.gdshaderinc"
void vertex(){ wp=VERTEX; wn=NORMAL; }
vec3 un(vec3 n){ return n*2.-1.; }
void tri(sampler2D d,sampler2D nm,vec3 p,vec3 w,vec3 n,out vec3 c,out vec3 nn){
	vec2 a=p.zy*vec2(1.,-1.),b=p.xz,e=p.xy*vec2(1.,-1.);
	c=texture(d,a).rgb*w.x+texture(d,b).rgb*w.y+texture(d,e).rgb*w.z;
	vec3 x=un(texture(nm,a).rgb),y=un(texture(nm,b).rgb),z=un(texture(nm,e).rgb);
	nn=vec3(0.,x.y,x.x)*w.x+vec3(y.x,0.,-y.y)*w.y+vec3(z.x,z.y,0.)*w.z; }
void fragment(){
	vec3 n=normalize(wn); vec3 w=pow(abs(n),vec3(5.)); w/=w.x+w.y+w.z;
	float n1=texture(noise_t,wp.xz*.013+wp.y*.007).r, n2=texture(noise_t,wp.xz*.071+wp.yy*.05).g, n3=texture(noise_t,(wp.xz+wp.yy)*.31).b;
	vec3 c1,b1,c2,b2; tri(rock_d,rock_n,wp/3.4,w,n,c1,b1); tri(lime_d,lime_n,wp/7.7,w,n,c2,b2);
	// second look at the same scans, turned and at another size: the pattern stops repeating far away
	vec3 q=vec3(wp.x*.80-wp.z*.60,wp.y,wp.x*.60+wp.z*.80); vec3 qn=vec3(n.x*.80-n.z*.60,n.y,n.x*.60+n.z*.80); vec3 qw=pow(abs(qn),vec3(5.)); qw/=qw.x+qw.y+qw.z;
	vec3 f1=texture(lime_d,q.zy*vec2(1.,-1.)/17.3).rgb*qw.x+texture(lime_d,q.xz/17.3).rgb*qw.y+texture(lime_d,q.xy*vec2(1.,-1.)/17.3).rgb*qw.z;
	float mixk=smoothstep(.40,.60,texture(noise_t,(wp.xz+wp.yy*.8)*.019+.37).g); float dist=length(wp-CAMERA_POSITION_WORLD); float fark=smoothstep(12.,45.,dist);
	c2=mix(c2,f1,max(mixk*.8,fark*.62)); b2*=mix(1.,.55,mixk);
	// close to the eye: fine grain and small cracks
	float nk=1.-smoothstep(3.5,9.,dist); if(nk>.0){ vec3 c4,b4; tri(rock_d,rock_n,wp/.71+3.7,w,n,c4,b4); float g4=dot(c4,vec3(.33)); c1*=mix(1.,mix(.55,1.5,smoothstep(.06,.34,g4)),nk*.75); b1+=b4*nk*.75; }
	float bed=texture(noise_t,vec2(wp.y*.045+n1*.12,.3)).r;                         // colour changes by rock bed
	float g1=dot(c1,vec3(.33)); float g2=dot(c2,vec3(.33));
	vec3 pale=mix(vec3(.44,.40,.33),vec3(.60,.56,.47),smoothstep(.35,.65,bed)); pale=mix(pale,vec3(.44,.37,.28),smoothstep(.55,.75,n1)*.4); pale=mix(pale,vec3(.36,.37,.36),smoothstep(.45,.65,n2)*.45);
	vec3 rc=pale*mix(.45,1.5,smoothstep(.05,.42,g1))*mix(.62,1.28,smoothstep(.15,.75,g2));
	// dark water streaks run down steep faces, lichen on shelves
	float streak=smoothstep(.52,.74,texture(noise_t,vec2((wp.x+wp.z)*.06,wp.y*.006)).g)*(1.-abs(n.y)); rc*=mix(1.,.5,streak*.85);
	vec3 bump=b1*.9+b2*.8;
	float up=n.y; float inside=1.-cave_open(wp+n*.8);
	float flatg=smoothstep(.62,.80,up+(n2-.5)*.25);
	vec3 cg,bg,cd,bd; vec2 uv=wp.xz; 
	cg=texture(grass_d,uv/2.6).rgb*mix(.75,1.15,n1); cg=mix(cg,texture(grass_d,uv/9.1).rgb,.35)*vec3(.38,.50,.24)*mix(vec3(1.10,1.03,.9),vec3(.8,.95,.8),n1); bg=un(texture(grass_n,uv/2.6).rgb); 
	cd=texture(dirt_d,uv/2.9).rgb; cd=mix(vec3(dot(cd,vec3(.33))),cd,.55)*vec3(.70,.66,.58); bd=un(texture(dirt_n,uv/2.9).rgb);
	float path=path_at(wp); float bare=clamp(smoothstep(.56,.72,n2*.6+n1*.45)*.6+path+inside*2.+smoothstep(.95,.78,up)*.8,0.,1.);
	vec3 gc=mix(cg,cd,bare); vec3 gb=mix(vec3(bg.x,0.,-bg.y),vec3(bd.x,0.,-bd.y),bare);
	float moss=smoothstep(.05,.6,up+(n3-.5)*.8)*smoothstep(.36,.56,n2)*(1.-inside); rc=mix(rc,vec3(.10,.125,.04)*(.5+2.2*g1),moss*.8);
	rc=mix(rc,rc*vec3(.66,.63,.60),inside*.6);
	vec3 col=mix(rc,gc,flatg); vec3 bb=mix(bump,gb,flatg);
	float wet=wet_at(wp)*mix(.6,1.,n2); col*=mix(1.,.5,wet);
	vec3 wnm=normalize(n+bb*.95); NORMAL=normalize((VIEW_MATRIX*vec4(wnm,0.)).xyz);
	ALBEDO=col; ROUGHNESS=mix(.93,.35,wet); SPECULAR=mix(.25,.5,wet); 
	float cav=mix(.55,1.,smoothstep(.0,.30,mix(g1,dot(gc,vec3(.4)),flatg)));
	EMISSION=col*gi(wp,wnm,n)*cav;
}
