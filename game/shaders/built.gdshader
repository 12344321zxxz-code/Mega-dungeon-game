shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Masonry, cut rock, planks: world-projected scans. Walls, floors and undersides may use different scans.
uniform sampler2D wall_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D wall_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D wall_a:filter_linear_mipmap,repeat_enable;
uniform sampler2D floor_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D floor_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D floor_a:filter_linear_mipmap,repeat_enable;
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable;
uniform float wall_m=2.6; uniform float floor_m=2.6; uniform vec3 wall_tint=vec3(1.); uniform vec3 floor_tint=vec3(1.); uniform float grime=.6; uniform float moss=.5; uniform float bump=1.; uniform bool along_x=false; uniform float gloss=0.; uniform float top_as_wall=0.; uniform float gray=0.;
uniform float floor_dirt=.5; uniform sampler2D dirt_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 wp; varying vec3 wn;
#include "gi.gdshaderinc"
void vertex(){ wp=VERTEX; wn=NORMAL; }
vec3 un(vec3 n){ return n*2.-1.; }
void fragment(){
	vec3 n=normalize(wn); float up=n.y; float ho=smoothstep(.55,.75,abs(up));
	float open=cave_open(wp+n*.7); if(ho>.0&&up>0.) ho*=1.-top_as_wall*smoothstep(.2,.6,open);
	vec2 h=abs(n.x)>abs(n.z)?vec2(wp.z,-wp.y):vec2(wp.x,-wp.y); vec3 tx=abs(n.x)>abs(n.z)?vec3(0.,0.,1.):vec3(1.,0.,0.);
	if(along_x){ h=h.yx; }
	float n1=texture(noise_t,wp.xz*.021+wp.y*.03).r,n2=texture(noise_t,(wp.xz+wp.yy*.7)*.09).g,n3=texture(noise_t,(wp.xz+wp.yy)*.43).b;
	vec2 uw=h/wall_m, uf=(along_x?wp.zx:wp.xz)/floor_m;
	vec3 cw=texture(wall_d,uw).rgb*wall_tint, cf=texture(floor_d,uf).rgb*floor_tint; vec3 aw=texture(wall_a,uw).rgb, af=texture(floor_a,uf).rgb;
	vec3 bw=un(texture(wall_n,uw).rgb), bf=un(texture(floor_n,uf).rgb);
	vec3 nw=along_x? vec3(0.,bw.x,0.)+tx*bw.y : vec3(0.,bw.y,0.)+tx*bw.x; vec3 nf=along_x? vec3(-bf.y,0.,bf.x):vec3(bf.x,0.,-bf.y);
	if(top_as_wall>.5&&abs(up)>.6){ cw=texture(wall_d,wp.xz/wall_m).rgb*wall_tint; aw=texture(wall_a,wp.xz/wall_m).rgb; bw=vec3(0.); } vec3 c=mix(cw,cf,ho); vec3 a=mix(aw,af,ho); vec3 bb=mix(nw,nf,ho);
		c=mix(c,vec3(dot(c,vec3(.3,.5,.2))),gray); c*=mix(.72,1.2,n1)*mix(1.,mix(.62,1.08,smoothstep(.25,.6,n2*.65+n3*.35)),grime*.8);
	c=mix(c,c*vec3(.72,.60,.46),smoothstep(.5,.75,n3*.5+n2*.5)*grime*.7);
	// rain streaks outside, damp foot inside
	float st=smoothstep(.5,.72,texture(noise_t,vec2(h.x*.11,wp.y*.012)).g)*(1.-ho); c*=mix(1.,.62,st*mix(.35,.9,open)*grime);
	float g=dot(c,vec3(.33)); float mo=smoothstep(.45,.68,n2+.22*max(up,0.)+.10*(1.-a.r))*moss*smoothstep(.05,.5,open)*(up<-.3?0.:1.); c=mix(c,vec3(.085,.10,.035)*(.6+2.2*g),mo*.85);
	float dirt=smoothstep(.42,.66,n2*.5+n1*.5+(1.-a.r)*.3)*floor_dirt*smoothstep(.75,.95,up)*(1.-top_as_wall*smoothstep(.2,.6,open)); vec3 du=texture(dirt_d,wp.xz/2.1).rgb; du=mix(vec3(dot(du,vec3(.33))),du,.5)*vec3(.62,.57,.50); c=mix(c,du,dirt); bb*=1.-dirt*.6;
	vec3 wnm=normalize(n+bb*bump*(1.-mo*.5)); NORMAL=normalize((VIEW_MATRIX*vec4(wnm,0.)).xyz);
	float wet=wet_at(wp)*.8+gloss*mix(.12,.9,smoothstep(1.7,.1,wp.y+n3*.8))*smoothstep(.35,.65,n2*.5+n3*.5); ALBEDO=c*mix(1.,.6,wet); ROUGHNESS=clamp(mix(a.g,.3,wet),.25,1.); SPECULAR=.3;
	EMISSION=ALBEDO*gi(wp,wnm,n)*mix(.35,1.,a.r);
}
