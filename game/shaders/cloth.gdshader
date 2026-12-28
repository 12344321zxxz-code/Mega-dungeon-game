shader_type spatial;
render_mode cull_disabled, diffuse_burley;
uniform vec3 col:source_color; uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; varying vec3 wp; varying vec3 wn;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){ float w=.5+.5*sin(UV.x*900.)*sin(UV.y*2100.); float n=texture(noise_t,UV*1.7).r; float n2=texture(noise_t,UV*6.).g; vec3 c=col*mix(.6,1.35,n)*mix(.8,1.1,w)*mix(1.,.55,smoothstep(.5,.7,n2)); ALBEDO=c; ROUGHNESS=.95; SPECULAR=.1; vec3 n0=normalize(wn); EMISSION=c*gi(wp,n0,n0*.4); }
