shader_type spatial;
render_mode blend_mix,diffuse_burley,specular_schlick_ggx;
// A pale film of lime over the cave wall, and on it what goblin hands painted in soot and red earth. The picture is laid on from the front.
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; uniform sampler2D rock_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D ta:filter_linear_mipmap,repeat_disable; uniform sampler2D tb:filter_linear_mipmap,repeat_disable; uniform vec3 ca:source_color=vec3(.0); uniform vec3 cb:source_color=vec3(.0);
uniform vec3 mid; uniform vec3 side; uniform vec2 size=vec2(2.); varying vec3 wp; varying vec3 wn; varying float vk;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); vk=COLOR.a; }
void fragment(){ vec3 n=normalize(wn); vec3 d=wp-mid; vec2 u=vec2(dot(d,side)/size.x+.5,.5-d.y/size.y); vec2 q=vec2(dot(wp,side),wp.y); float a=texture(noise_t,q*.23).r,b=texture(noise_t,q*.9).g,c=texture(noise_t,q*3.1).b; float g=dot(texture(rock_d,q*.6).rgb,vec3(.33));
	vec3 col=mix(vec3(.30,.27,.215),vec3(.43,.40,.335),smoothstep(.35,.65,a*.6+b*.4))*mix(.62,1.2,smoothstep(.10,.50,g)); col=mix(col,vec3(.22,.15,.085),smoothstep(.56,.70,texture(noise_t,vec2(q.x*.35,q.y*.05)).b)*.5); float in_=step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.); float wear=smoothstep(.12,.34,g+(c-.5)*.25);
	float A=texture(ta,u).a*in_,B=texture(tb,u).a*in_; col=mix(col,ca*mix(.8,1.5,g),A*mix(.62,.96,wear)); col=mix(col,cb*mix(.7,1.6,g),B*mix(.62,.96,wear)); float flake=smoothstep(.60,.68,b*.6+c*.4+(1.-vk)*.12); ALPHA=smoothstep(.22,.42,vk+(a-.5)*.7+(c-.5)*.2)*(1.-flake*.85); ALBEDO=col; ROUGHNESS=.85; SPECULAR=.25; vec3 N=normalize(n+vec3(b-.5,c-.5,a-.5)*.45); NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz); EMISSION=col*gi(wp,N,n); }
