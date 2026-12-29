shader_type spatial;
render_mode blend_mix,diffuse_burley,specular_schlick_ggx;
// Gypsum in the wall. Thousands of small faces, each looks its own way: one after the other they catch the lantern while you walk.
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; uniform float skin=1.; uniform float size=62.; varying vec3 wp; varying vec3 wn; varying float vk; varying float vein; varying float dist;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); vk=COLOR.a; }
vec3 h3(vec3 p){ p=vec3(dot(p,vec3(127.1,311.7,74.7)),dot(p,vec3(269.5,183.3,246.1)),dot(p,vec3(113.5,271.9,124.6))); return fract(sin(p)*43758.5453); }
void fragment(){ vec3 n=normalize(wn); float u=wp.x*.8+wp.z; float a=texture(noise_t,vec2(u*.06,wp.y*.16)).r,b=texture(noise_t,vec2(u*.23,wp.y*.9+a*.6)).g,c=texture(noise_t,vec2(u*2.1,wp.y*3.)).b; float band=abs(sin((wp.y+u*.10+(a-.5)*1.5)*4.6)); dist=length(VERTEX);
	vein=mix(1.,smoothstep(.60,.86,band*.72+b*.45+(c-.5)*.25),skin); vec3 col=mix(mix(vec3(.25,.205,.14),vec3(.42,.42,.40),smoothstep(.35,.7,b)),vec3(.52,.57,.60),(1.-skin)*.7)*mix(.72,1.15,c); ALBEDO=col; ALPHA=mix(1.,vein*smoothstep(.08,.5,vk+(b-.5)*.4),skin); ROUGHNESS=.35; SPECULAR=.5; vec3 N=normalize(n+vec3(b-.5,c-.5,a-.5)*.7); NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz); EMISSION=col*gi(wp,N,n); }
void light(){ float nl=max(dot(NORMAL,LIGHT),0.); DIFFUSE_LIGHT+=(nl*.75+.10)*ATTENUATION*LIGHT_COLOR/PI; vec3 Hw=normalize((INV_VIEW_MATRIX*vec4(LIGHT+VIEW,0.)).xyz); float s=0.; 
	for(int i=0;i<2;i++){ float z=size*(i==0?1.:.38); vec3 q=floor(wp*z); vec3 r=normalize(h3(q)*2.-1.+normalize(wn)*.8); vec3 f=fract(wp*z)-.5; s+=pow(max(dot(r,Hw),0.),i==0?260.:420.)*smoothstep(.5,.15,length(f))*(i==0?9.:26.); } SPECULAR_LIGHT+=s*vein*ATTENUATION*LIGHT_COLOR*(1.-smoothstep(7.,16.,dist)*.8); }
