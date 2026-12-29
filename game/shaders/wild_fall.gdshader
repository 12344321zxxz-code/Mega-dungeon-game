shader_type spatial;
render_mode blend_mix,depth_draw_never,cull_disabled,diffuse_lambert_wrap,specular_disabled,shadows_disabled;
// Falling and running water. UV = metres across and along the flow, so it moves with the rock. COLOR: r beats on a ledge, g top..bottom, b layer, a edge
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; uniform float speed=4.4; uniform float body=.44; uniform float clear_=0.; uniform float stretch=1.; uniform vec3 tint:source_color=vec3(.86,.94,1.);
varying vec3 wp; varying vec4 vk;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; vk=COLOR; }
void fragment(){ float t=TIME*speed; vec2 u=UV; float l=vk.b*5.; float bend=(texture(noise_t,vec2(u.x*.10+l,(u.y-t*.5)*.05)).r-.5)*.8; float s=stretch;
	float st=texture(noise_t,vec2(u.x*1.05+bend+l,(u.y-t)*.055*s)).r, m=texture(noise_t,vec2(u.x*3.3+bend*2.+l*3.,(u.y-t*1.25)*.060*s)).g, fi=texture(noise_t,vec2(u.x*8.3+bend*3.,(u.y-t*1.4)*.13*s)).b;
	float away=smoothstep(12.,48.,length(VERTEX)); float lo=texture(noise_t,vec2(u.x*.42+l*2.,(u.y-t*.8)*.028*s)).g; float d=vk.a*(body+vk.r*.75+away*.42)-l*.05+(lo-.5)*(1.5+away*1.6)+(st-.5)*2.6+(m-.5)*2.0+(fi-.5)*1.3; float a=smoothstep(.10,.80,d)*smoothstep(0.,.45,vk.a); float near_=smoothstep(.25,.9,length(VERTEX));
	vec3 c=tint*mix(.55,1.25,clamp(smoothstep(.25,1.2,d+vk.r*.6)+away*.35,0.,1.)); vec3 L=gi(wp,normalize(vec3(0.,.55,.85)),vec3(0.,.6,1.6));
	if(clear_>.5){ a=vk.a*mix(.16,.62,smoothstep(.50,.74,st*.45+m*.35+fi*.3)); c=mix(vec3(.20,.34,.28),vec3(.80,.88,.84),smoothstep(.50,.72,st*.45+m*.35+fi*.3)); }
	ALBEDO=c*.74; EMISSION=c*L*.95; ALPHA=a*near_*mix(.95,.72,vk.g*(1.-vk.r)); ROUGHNESS=.5; NORMAL=normalize((VIEW_MATRIX*vec4(normalize(vec3((m-.5)*.8,.62,.8)),0.)).xyz); }
