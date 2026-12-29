shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
// The two half balls. brass=1 gives hot water, brass=0 is silvered glass that takes it in. Lines run over them: out of the one, into the other.
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; uniform float brass=1.; varying vec3 lp; varying vec3 wp; varying vec3 wn;
#include "gi.gdshaderinc"
void vertex(){ lp=VERTEX; wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){ vec3 n=normalize(wn); float a=atan(lp.z,lp.x)/6.2832; float y=acos(clamp(normalize(lp).y,0.,1.))/1.57; float dir=brass>.5?-1.:1.; float s=texture(noise_t,vec2(a*3.,y*.35+TIME*.06*dir)).r; float lines=smoothstep(.55,.72,s); vec3 v=normalize(wp-CAMERA_POSITION_WORLD); vec3 r=reflect(v,n); float sk=smoothstep(-.1,.9,r.y); float g=texture(noise_t,r.xz*.35+.5).g;
	vec3 base=brass>.5?mix(vec3(.42,.24,.07),vec3(.85,.58,.22),g):mix(vec3(.25,.33,.36),vec3(.85,.93,.95),g); vec3 L=gi(wp,vec3(0.,1.,0.),vec3(0.,1.5,0.)); ALBEDO=base*.5; METALLIC=.4; ROUGHNESS=.18; EMISSION=base*L*(.35+1.3*sk)+base*lines*(brass>.5?.10:.16)+gi_spec(wp,v,n,.1,.5); }
