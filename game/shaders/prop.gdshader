shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Every downloaded or made object gets our light, our dust and our damp.
uniform sampler2D tex:source_color,filter_linear_mipmap_anisotropic,hint_default_white; uniform sampler2D nrm:hint_normal,filter_linear_mipmap_anisotropic; uniform sampler2D orm:filter_linear_mipmap,hint_default_white; uniform sampler2D emi:source_color,hint_default_black; uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable;
uniform vec3 tint=vec3(1.); uniform float gray=0.; uniform float rough_=1.; uniform float metal_=0.; uniform float dust=.35; uniform float moss=0.; uniform float emi_k=0.; uniform float fade=1.; uniform vec3 hurt=vec3(0.); uniform float pol=0.; uniform vec3 pol_lo:source_color=vec3(.40,.19,.15); uniform vec3 pol_hi:source_color=vec3(.70,.52,.22); uniform float pol_y=2.6; // traces of paint; above pol_y gold
varying vec3 wp; varying vec3 gn;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; gn=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){
	vec3 c=texture(tex,UV).rgb; c=mix(c,vec3(dot(c,vec3(.3,.55,.15))),gray)*tint; vec3 o=texture(orm,UV).rgb; float n2=texture(noise_t,wp.xz*.23+wp.y*.17).g; float up=normalize(gn).y;
	c=mix(c,vec3(.30,.26,.20),dust*smoothstep(.3,.9,up)*smoothstep(.35,.6,n2)*.7); float m=moss*smoothstep(.1,.7,up+(n2-.5)*1.4); c=mix(c,vec3(.11,.13,.045)*(.5+2.*dot(c,vec3(.33))),m*.8);
	float gold=0.; if(pol>0.){ float a=texture(noise_t,wp.xy*.9+wp.z*.7).r*.5+texture(noise_t,wp.zy*2.3).b*.3+n2*.2; float hi=step(pol_y,wp.y); float m2=smoothstep(.56-.10*hi,.68-.10*hi,a+(dot(c,vec3(.33))-.3)*-.25)*pol; c=mix(c,mix(pol_lo,pol_hi,hi)*mix(.6,1.3,dot(c,vec3(.33))*1.6),m2*mix(.55,.85,hi)); gold=m2*hi; }
	NORMAL_MAP=texture(nrm,UV).rgb; ALBEDO=c+hurt; ROUGHNESS=mix(clamp(o.g*rough_,.15,1.),.42,gold); METALLIC=mix(o.b*metal_,.55,gold); SPECULAR=.3; vec3 n=normalize(gn); float k=.55+.45*smoothstep(0.,.35,dot(c,vec3(.6))); EMISSION=c*gi(wp,n,n)*k*mix(.4,1.,o.r)*(1.-METALLIC*.4)+texture(emi,UV).rgb*emi_k; }
