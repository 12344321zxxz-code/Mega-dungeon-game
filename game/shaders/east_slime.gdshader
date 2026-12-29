shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Green slime: wet, slow, a little light comes through its thin edges. "lift" 0..1 makes it reach out
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; uniform float lift=0.; uniform float life=1.;
varying vec3 wp; varying vec3 gn;
#include "gi.gdshaderinc"
void vertex(){ vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; float a=TIME*.55+w.x*9.+w.z*7.; VERTEX+=NORMAL*(.007*sin(a)+.005*sin(a*2.3+w.y*30.))*life; VERTEX.y-=lift*.10*smoothstep(-.01,-.06,VERTEX.y); wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; gn=normalize(mat3(MODEL_MATRIX)*NORMAL); }
void fragment(){ float n1=texture(noise_t,wp.xz*1.7+vec2(TIME*.012,wp.y)).r,n2=texture(noise_t,wp.zx*6.+wp.y*3.-TIME*.02).g; vec3 n=normalize(gn+vec3(n1-.5,0.,n2-.5)*.5); vec3 v=normalize(wp-CAMERA_POSITION_WORLD); float th=pow(1.-abs(dot(n,v)),1.6);
	vec3 c=mix(vec3(.022,.050,.012),vec3(.085,.150,.030),n1*.6+th*.7); c=mix(c,vec3(.13,.14,.05),smoothstep(.62,.72,n2)*.5); c*=mix(.35,1.,life); NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz); ALBEDO=c; ROUGHNESS=mix(.55,.10+.12*n2,life); SPECULAR=.7; BACKLIGHT=vec3(.05,.12,.02); EMISSION=c*gi(wp,n,n)*(1.+th)+gi_spec(wp,v,n,.15,.05); }
