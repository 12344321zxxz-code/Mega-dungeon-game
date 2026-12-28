shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Every downloaded or made object gets our light, our dust and our damp.
uniform sampler2D tex:source_color,filter_linear_mipmap_anisotropic,hint_default_white; uniform sampler2D nrm:hint_normal,filter_linear_mipmap_anisotropic; uniform sampler2D orm:filter_linear_mipmap,hint_default_white; uniform sampler2D emi:source_color,hint_default_black; uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable;
uniform vec3 tint=vec3(1.); uniform float gray=0.; uniform float rough_=1.; uniform float metal_=0.; uniform float dust=.35; uniform float moss=0.; uniform float emi_k=0.; uniform float fade=1.; uniform vec3 hurt=vec3(0.);
varying vec3 wp; varying vec3 gn;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; gn=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){
	vec3 c=texture(tex,UV).rgb; c=mix(c,vec3(dot(c,vec3(.3,.55,.15))),gray)*tint; vec3 o=texture(orm,UV).rgb; float n2=texture(noise_t,wp.xz*.23+wp.y*.17).g; float up=normalize(gn).y;
	c=mix(c,vec3(.30,.26,.20),dust*smoothstep(.3,.9,up)*smoothstep(.35,.6,n2)*.7); float m=moss*smoothstep(.1,.7,up+(n2-.5)*1.4); c=mix(c,vec3(.11,.13,.045)*(.5+2.*dot(c,vec3(.33))),m*.8);
	NORMAL_MAP=texture(nrm,UV).rgb; ALBEDO=c+hurt; ROUGHNESS=clamp(o.g*rough_,.15,1.); METALLIC=o.b*metal_; SPECULAR=.3; vec3 n=normalize(gn); float k=.55+.45*smoothstep(0.,.35,dot(c,vec3(.6))); EMISSION=c*gi(wp,n,n)*k*mix(.4,1.,o.r)*(1.-METALLIC*.4)+texture(emi,UV).rgb*emi_k; }
