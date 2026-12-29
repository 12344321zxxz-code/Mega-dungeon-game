shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, depth_prepass_alpha;
uniform sampler2D tex:source_color,filter_linear_mipmap_anisotropic; uniform vec3 tint=vec3(1.); uniform float sway=1.; uniform float cut=.38; uniform float thin=.5; uniform bool cards=true; uniform float autumn=0.;
varying vec3 wp; varying vec3 gn; varying float ao; varying float rnd; varying float cr;
#include "gi.gdshaderinc"
void vertex(){
	vec3 o=MODEL_MATRIX[3].xyz; float ph=o.x*.35+o.z*.27; float h=cards?COLOR.g:clamp(VERTEX.y*2.5,0.,1.); vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	float g=sin(TIME*.7+ph)*.6+sin(TIME*1.7+ph*2.3+w.y*.4)*.3; float f=sin(TIME*3.1+COLOR.b*40.+w.x*2.)*.35; w+=vec3(g,0.,g*.6)*h*h*.22*sway+vec3(f,f*.5,-f)*.022*sway*(cards?1.:h);
	VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz; wp=w; gn=normalize(mat3(MODEL_MATRIX)*NORMAL); cr=fract(COLOR.b*7.3+o.x*.13); ao=cards?COLOR.r:mix(.45,1.,h); rnd=fract(sin(dot(o.xz,vec2(12.9,78.2)))*43758.5); }
void fragment(){
	vec4 t=texture(tex,UV); vec2 sz=vec2(textureSize(tex,0)); vec2 dx=dFdx(UV)*sz,dy=dFdy(UV)*sz; float lod=max(0.,.5*log2(max(dot(dx,dx),dot(dy,dy)))); float a=t.a*(1.+lod*.28);
	ALPHA=a; ALPHA_SCISSOR_THRESHOLD=cut; vec3 c=t.rgb*tint*mix(vec3(.85,.9,.8),vec3(1.15,1.05,.95),rnd); if(autumn>0.){ float l=dot(t.rgb,vec3(.3,.5,.2)); float k=clamp(rnd*.55+cr*.45+(rnd-.5)*.35,0.,1.); vec3 p=k<.4?mix(vec3(.62,.24,.05),vec3(.86,.45,.08),k/.4):k<.8?mix(vec3(.86,.45,.08),vec3(.92,.66,.16),(k-.4)/.4):mix(vec3(.92,.66,.16),vec3(.50,.55,.16),(k-.8)/.2); c=mix(c,p*l*2.1,autumn); } vec3 n=normalize(gn); ALBEDO=c*mix(.6,1.,ao); NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz); ROUGHNESS=.75; SPECULAR=.15; BACKLIGHT=c*mix(vec3(1.1,1.2,.5),vec3(1.25,.95,.45),autumn)*thin; AO=ao; EMISSION=ALBEDO*gi(wp,n,vec3(0.,1.,0.))*ao; }
