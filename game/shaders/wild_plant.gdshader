shader_type spatial;
render_mode cull_disabled,diffuse_burley,specular_schlick_ggx;
// Things painted by their corner colours: reeds, lily pads, birds, centipede. COLOR.a moves: sway in the wind, or beat of a wing
uniform float sway=0.; uniform float flap=0.; uniform float beat=9.; uniform float thin=.5; uniform float gloss=.25; uniform float swim=0.; instance uniform float phase=0.; instance uniform float glide=0.; instance uniform float hurt=0.; instance uniform float shade_=1.;
varying vec3 wp; varying vec3 gn; varying vec3 vc;
#include "gi.gdshaderinc"
void vertex(){ vec3 v=VERTEX; float w=COLOR.a; vec3 o=MODEL_MATRIX[3].xyz; if(flap>0.){ v.y+=w*flap*mix(sin(TIME*beat+phase),.35,glide); v.x*=1.-w*.12*abs(sin(TIME*beat+phase)); } if(swim>0.) v.x+=sin(TIME*5.+phase-w*4.)*w*w*swim;
	vec3 q=(MODEL_MATRIX*vec4(v,1.)).xyz; if(sway>0.){ float g=sin(TIME*1.05+o.x*.4+o.z*.33)*.5+sin(TIME*2.2+o.x*.9)*.22+.3; q+=vec3(-.8,-.12,.35)*g*w*w*sway; } wp=q; VERTEX=(inverse(MODEL_MATRIX)*vec4(q,1.)).xyz; gn=normalize(mat3(MODEL_MATRIX)*NORMAL); vc=COLOR.rgb*shade_; }
void fragment(){ vec3 n=normalize(gn); if(!FRONT_FACING&&thin<.1) n=-n; vec3 a=mix(vc,vec3(.5,.05,.02),hurt*.4); ALBEDO=a; BACKLIGHT=a*thin; ROUGHNESS=1.-gloss*2.; SPECULAR=.35; NORMAL=normalize((VIEW_MATRIX*vec4(n,0.)).xyz); EMISSION=a*gi(wp,n,vec3(0.,.8,0.)); }
