shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;
// Creatures: scan or painted skin, lit by the stored light at the body, plus sun and lantern. "hurt" flashes on a hit.
uniform sampler2D tex:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D nrm:hint_normal,filter_linear_mipmap; uniform sampler2D orm:hint_default_white,filter_linear_mipmap; uniform sampler2D emi:source_color,hint_default_white,filter_linear_mipmap;
uniform vec4 tint:source_color=vec4(1.); uniform float rough=.8; uniform float metal=0.; uniform float emi_k=0.; instance uniform float hurt=0.; instance uniform float fade=1.;
varying vec3 wp; varying vec3 wn;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){ vec4 t=texture(tex,UV)*tint; t.rgb*=COLOR.rgb; vec3 o=texture(orm,UV).rgb; ALPHA=t.a; ALPHA_SCISSOR_THRESHOLD=.4;
	ALBEDO=mix(t.rgb,vec3(.45,.05,.02),hurt*.45); NORMAL_MAP=texture(nrm,UV).rgb; ROUGHNESS=clamp(o.g*rough,.2,1.); METALLIC=o.b*metal; SPECULAR=.35;
	vec3 n=normalize(wn)*(FRONT_FACING?1.:-1.); EMISSION=ALBEDO*gi(wp,n,n*.6)*(1.-.5*METALLIC)+texture(emi,UV).rgb*emi_k; }
