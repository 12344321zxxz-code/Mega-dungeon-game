shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Cloth and hide: like prop.gdshader, but seen from both sides, with torn edges and moth holes (blue channel of the orm picture), a weave that shows close up, light that comes through, and wind.
// Vertex colour: r = how far the wind moves it, g and b = metres per picture width and height / 4 (0 = no weave).
uniform sampler2D tex:source_color,filter_linear_mipmap_anisotropic,hint_default_white; uniform sampler2D nrm:hint_normal,filter_linear_mipmap_anisotropic; uniform sampler2D orm:filter_linear_mipmap_anisotropic,hint_default_white; uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; uniform sampler2D weave_t:filter_linear_mipmap_anisotropic,repeat_enable;
uniform vec3 tint=vec3(1.); uniform float gray=0.; uniform float rough_=1.; uniform float metal_=0.; uniform float dust=.08; uniform float moss=0.; uniform vec3 hurt=vec3(0.); uniform float weave=1.; uniform float weave_m=.27; uniform float thin=.25; uniform float wind=1.;
varying vec3 wp; varying vec3 gn; varying vec2 mpu;
#include "gi.gdshaderinc"
void vertex(){
	vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; vec3 o=MODEL_MATRIX[3].xyz; float ph=o.x*1.7+o.z*2.3; float g=sin(TIME*.9+ph)*.6+sin(TIME*2.1+ph*1.7+w.y*3.)*.3+sin(TIME*4.3+w.x*5.+w.y*6.)*.12;
	w+=vec3(g,0.,sin(TIME*1.3+ph*.7)*.6+g*.3)*COLOR.r*COLOR.r*.10*wind; VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz; wp=w; gn=normalize(mat3(MODEL_MATRIX)*NORMAL); mpu=COLOR.gb*4.; }
void fragment(){
	vec4 o=texture(orm,UV); vec2 sz=vec2(textureSize(orm,0)); vec2 dx=dFdx(UV)*sz,dy=dFdy(UV)*sz; float lod=max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy))+1e-9)); ALPHA=o.b*(1.+lod*.25); ALPHA_SCISSOR_THRESHOLD=.45;
	vec3 n=normalize(gn)*(FRONT_FACING?1.:-1.); vec3 c=texture(tex,UV).rgb; c=mix(c,vec3(dot(c,vec3(.3,.55,.15))),gray)*tint; float n2=texture(noise_t,wp.xz*.23+wp.y*.17).g; float up=n.y; vec3 nm=texture(nrm,UV).rgb;
	if(mpu.x>0.){ vec3 w=texture(weave_t,UV*mpu/weave_m).rgb; c*=mix(1.,w.b*2.,.8*weave); nm.xy=clamp(nm.xy+(w.rg-.5)*.8*weave,0.,1.); }
	c=mix(c,vec3(.30,.26,.20),dust*smoothstep(.3,.9,up)*smoothstep(.35,.6,n2)*.6); float m=moss*smoothstep(.1,.7,up+(n2-.5)*1.4); c=mix(c,vec3(.11,.13,.045)*(.5+2.*dot(c,vec3(.33))),m*.8);
	NORMAL_MAP=nm; ALBEDO=c+hurt; ROUGHNESS=clamp(o.g*rough_,.2,1.); METALLIC=0.; SPECULAR=.18; BACKLIGHT=c*thin; float k=.55+.45*smoothstep(0.,.35,dot(c,vec3(.6))); EMISSION=c*gi(wp,n,n*.4)*k*mix(.35,1.,o.r); }
