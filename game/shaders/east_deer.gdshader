shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// A deer without a skeleton: legs swing about the hip, the neck goes down to graze.
uniform sampler2D tex:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D nrm:hint_normal,filter_linear_mipmap_anisotropic;
instance uniform float gait=0.; instance uniform float phase=0.; instance uniform float graze=0.;
varying vec3 wp; varying vec3 gn;
#include "gi.gdshaderinc"
vec2 rot(vec2 v,float a){ return vec2(v.x*cos(a)-v.y*sin(a),v.x*sin(a)+v.y*cos(a)); }
void vertex(){
	vec3 v=VERTEX,n=NORMAL; float leg=smoothstep(.66,.50,v.y); float front=step(0.,v.z); float side=sign(v.x); float ph=phase+(front>.5?0.:2.2)+(side>0.?0.:.75); float a=sin(ph)*gait*leg; vec2 h=vec2(front>.5?.27:-.30,.62);
	vec2 q=rot(v.zy-h,a)+h; float knee=max(0.,cos(ph))*gait*smoothstep(.40,.30,v.y); q.x-=knee*(front>.5?1.:.8)*(.40-v.y)*.9; q.y+=knee*.10; if(leg>0.){ v.z=q.x; v.y=q.y; n.zy=rot(n.zy,a); }
	float nk=smoothstep(.30,.50,v.z)*smoothstep(.70,.86,v.y); float g=-graze*1.75*nk; vec2 r=vec2(.32,.84); vec2 u=rot(v.zy-r,g)+r; v.z=mix(v.z,u.x,step(.001,nk)); v.y=mix(v.y,u.y,step(.001,nk)); n.zy=rot(n.zy,g); v.y+=abs(sin(phase*.5))*gait*.10;
	VERTEX=v; NORMAL=n; wp=(MODEL_MATRIX*vec4(v,1.)).xyz; gn=normalize(mat3(MODEL_MATRIX)*n); }
void fragment(){ vec3 c=texture(tex,UV).rgb; vec3 n=normalize(gn); NORMAL_MAP=texture(nrm,UV).rgb; ALBEDO=c; ROUGHNESS=.9; SPECULAR=.25; EMISSION=c*gi(wp,n,n); }
