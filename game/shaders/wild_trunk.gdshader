shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
// The dead trunk in the copse: old bark, and a face in a helmet where the bark was cut away. The model lies along x, it is stood up in the game.
uniform sampler2D tex:source_color,filter_linear_mipmap_anisotropic; uniform sampler2D nrm:hint_normal,filter_linear_mipmap; uniform sampler2D helm:source_color,filter_linear_mipmap_anisotropic,repeat_disable; uniform sampler2D helm_n:filter_linear_mipmap,repeat_disable; uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable;
uniform vec2 mid=vec2(-.38,.64); uniform vec2 size=vec2(.62,.44); varying vec3 lp; varying vec3 ln; varying vec3 wp; varying vec3 gn; varying mat3 mm;
#include "gi.gdshaderinc"
void vertex(){ lp=VERTEX; ln=NORMAL; mm=mat3(MODEL_MATRIX); wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; gn=normalize(mm*NORMAL); }
void fragment(){ vec3 a=texture(tex,UV).rgb; float l=dot(a,vec3(.3,.55,.15)); vec3 col=mix(vec3(l),a,.35)*vec3(.80,.82,.80); float m=texture(noise_t,wp.xz*.4+wp.y*.23).g; col=mix(col,vec3(.075,.105,.03)*(.6+l*3.),smoothstep(.50,.66,m)*smoothstep(1.9,.2,wp.y)*.8); vec3 n=normalize(gn);
	vec2 u=vec2(.5+(lp.y-mid.y)/size.y,.5-(lp.x-mid.x)/size.x); vec4 h=texture(helm,u); float k=h.a*step(0.,u.x)*step(u.x,1.)*step(0.,u.y)*step(u.y,1.)*smoothstep(-.05,-.35,ln.z); vec3 hn=texture(helm_n,u).rgb*2.-1.; vec3 N=normalize(n+mm*vec3(-hn.y,hn.x,0.)*1.1*k);
	NORMAL_MAP=mix(texture(nrm,UV).rgb,vec3(.5,.5,1.),k); float age=texture(noise_t,lp.xy*1.7).g; col=mix(col,h.rgb*vec3(.50,.49,.46)*mix(.55,1.2,age),k*mix(.72,1.,age)); ALBEDO=col; ROUGHNESS=.85; SPECULAR=.25; if(k>.02) NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz); EMISSION=col*gi(wp,mix(n,N,k),n)*(k>.5?1.25:1.); }
