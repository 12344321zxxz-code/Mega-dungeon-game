shader_type spatial;
render_mode blend_mix,depth_draw_never,diffuse_burley,specular_schlick_ggx,shadows_disabled;
// A wet, dark skin on the rock beside the fall, with a thin film of water that shines and moss at its edge.
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; varying vec3 wp; varying vec3 wn; varying float vk;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); vk=COLOR.a; }
void fragment(){ vec3 n=normalize(wn); float a=texture(noise_t,vec2(wp.x*.33,wp.y*.05)).r,b=texture(noise_t,wp.xy*.31+wp.z*.2).g,c=texture(noise_t,wp.xy*1.3+wp.z).b,run=texture(noise_t,vec2(wp.x*.9+wp.z*.4,wp.y*.13+TIME*.30)).r; float m=smoothstep(.30,.62,vk*1.05+(a-.5)*.9+(b-.5)*.4); 
	float moss=.8*smoothstep(.54,.72,b*.7+c*.35)*smoothstep(.05,.7,n.y+.25)*(1.-smoothstep(.75,1.,vk)*.4); vec3 col=mix(vec3(.020,.024,.026),vec3(.034,.056,.016)*(.6+c),moss); vec3 N=normalize(n+vec3((run-.5)*.55,(c-.5)*.35,(b-.5)*.5));
	ALBEDO=col; ALPHA=m*mix(.78,.86,moss); ROUGHNESS=mix(.20,.85,moss); SPECULAR=mix(.6,.2,moss); NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz); EMISSION=col*gi(wp,N,n)+gi_spec(wp,normalize(wp-CAMERA_POSITION_WORLD),N,.25,.05)*(1.-moss)*1.3; }
