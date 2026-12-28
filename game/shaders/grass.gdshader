shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
varying vec3 wp; varying vec3 col; varying float tip; varying float o; uniform float calm=0.; // 1 = grey-green, tired grass
#include "gi.gdshaderinc"
void vertex(){
	vec3 b=MODEL_MATRIX[3].xyz; vec3 w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; float t=UV.y; float ph=b.x*.4+b.z*.33; float g=sin(TIME*1.1+ph)*.5+sin(TIME*2.3+ph*1.9)*.25+.35; w+=vec3(-.8,-.18,.35)*g*t*t*.16*(w.y-b.y+.1)*3.;
	float d=distance(b,CAMERA_POSITION_WORLD); float f=1.-smoothstep(26.,40.,d); w.y=mix(b.y-.05,w.y,f); VERTEX=(inverse(MODEL_MATRIX)*vec4(w,1.)).xyz; wp=w; tip=t; o=UV.x;
	float dry=INSTANCE_CUSTOM.x; vec3 gr=mix(vec3(.075,.105,.022),vec3(.23,.19,.085),smoothstep(.25,.8,dry+(o-.5)*.35)); col=gr*mix(.8,1.25,o); col=mix(col,mix(vec3(dot(col,vec3(.33))),col,.50)*vec3(.92,.98,.90),calm); NORMAL=normalize(mix(NORMAL,vec3(0.,1.,0.),.75)); }
void fragment(){ vec3 c=mix(col*.42,col*1.55,tip); ALBEDO=c; ROUGHNESS=.8; BACKLIGHT=c*.75; NORMAL=normalize((VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz); EMISSION=c*gi(wp,vec3(0.,1.,0.),vec3(0.,1.,0.))*mix(.45,1.,tip); }
