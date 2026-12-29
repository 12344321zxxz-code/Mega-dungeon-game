shader_type spatial;
render_mode cull_disabled,shadows_disabled,diffuse_burley,specular_disabled;
// Many small things in the air, moved here and not by the processor. kind 0 falling leaves, 1 midges. INSTANCE_CUSTOM = four random numbers
uniform vec3 box=vec3(14.,8.,14.); uniform int kind=0; uniform sampler2D tex:source_color; varying vec3 wp; varying vec3 vc; varying float al;
#include "gi.gdshaderinc"
void vertex(){ vec4 r=INSTANCE_CUSTOM; vec3 o=MODEL_MATRIX[3].xyz; float t=TIME; vec3 p; vec3 v=VERTEX;
	if(kind==0){ float s=.32+.30*r.w; float y=fract(r.y-t*s/box.y); float a=t*(1.+r.x*1.6)+r.z*6.28; p=vec3((r.x-.5)*box.x-(1.-y)*1.4+sin(a)*.45*r.w,y*box.y,(r.z-.5)*box.z+cos(a*.8)*.40*r.x); float ca=cos(a*1.3),sa=sin(a*1.3); v=vec3(v.x*ca-v.y*sa,v.x*sa+v.y*ca,v.z); ca=cos(a*.7+r.y*6.); sa=sin(a*.7+r.y*6.); v=vec3(v.x*ca+v.z*sa,v.y,-v.x*sa+v.z*ca); v*=1.+.5*r.w; float q=fract(r.w*7.3); vc=q<.4?vec3(.25,.085,.016):q<.8?vec3(.36,.18,.028):vec3(.30,.25,.055); al=1.; wp=o+p+v; VERTEX=(inverse(MODEL_MATRIX)*vec4(wp,1.)).xyz; }
	else { vec3 q=vec3(sin(t*(1.1+r.x)+r.y*40.)+sin(t*3.7*r.y+r.z*20.)*.5,sin(t*(1.7+r.z)+r.x*30.)*.8,cos(t*(.9+r.y)+r.w*40.)+sin(t*4.1*r.x+r.w*9.)*.5); p=(r.xyz-.5)*box+q*.32; wp=o+p; vec3 rt=INV_VIEW_MATRIX[0].xyz,up=INV_VIEW_MATRIX[1].xyz; wp+=(rt*VERTEX.x+up*VERTEX.z)*.16; VERTEX=(inverse(MODEL_MATRIX)*vec4(wp,1.)).xyz; vc=vec3(.75,.68,.48); al=1.; } NORMAL=vec3(0.,1.,0.); }
void fragment(){ if(kind==0){ vec2 q=UV*2.-1.; float w=.62*(1.-q.y*q.y)*(1.+.35*sin(q.y*11.)); if(abs(q.x)>w) discard; } if(kind==1){ vec2 u=UV-.5; if(dot(u,u)>.2) discard; } ALBEDO=vc; BACKLIGHT=vc*.8; ROUGHNESS=.8; EMISSION=vc*gi(wp,vec3(0.,1.,0.),vec3(0.,1.,0.)); NORMAL=normalize((VIEW_MATRIX*vec4(0.,1.,0.,0.)).xyz); }
