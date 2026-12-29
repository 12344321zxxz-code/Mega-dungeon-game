shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
// Limestone that hot water has built up in rings: cream where it is dry, amber and green where it is wet. COLOR: r wet, g living green, b shade
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; uniform sampler2D rock_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable; varying vec3 wp; varying vec3 wn; varying vec4 vk;
#include "gi.gdshaderinc"
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; wn=normalize(mat3(MODEL_MATRIX)*NORMAL); vk=COLOR; }
void fragment(){ vec3 n=normalize(wn); float a=texture(noise_t,wp.xz*.21).r,b=texture(noise_t,wp.xz*.9+wp.y).g,c=texture(noise_t,wp.xz*4.1+wp.y*3.).b; float ring=sin(wp.y*150.+a*9.+b*3.); float wall=1.-smoothstep(.55,.92,n.y);
	vec3 dry=mix(vec3(.27,.235,.175),vec3(.37,.33,.255),b); vec3 amber=mix(vec3(.25,.125,.035),vec3(.36,.23,.075),c); vec3 gr=mix(vec3(.05,.095,.025),vec3(.17,.20,.04),b); 
	vec3 col=mix(dry,amber,smoothstep(.30,.75,vk.r*.75+a*.35)*.75); col=mix(col,gr,smoothstep(.34,.72,vk.g*.95+(b-.5)*.7)*.85); col*=mix(1.,.80+.20*ring,wall*.7)*mix(.55,1.05,vk.b)*mix(.8,1.1,c); vec3 bn=texture(rock_n,wp.xz*.8).rgb*2.-1.;
	vec3 N=normalize(n+vec3(bn.x,0.,-bn.y)*.35+vec3(0.,ring*.12*wall,0.)+vec3((c-.5)*.25,0.,(b-.5)*.25)); float wet=smoothstep(.25,.8,vk.r); ALBEDO=col*mix(1.,.72,wet); ROUGHNESS=mix(.85,.22,wet); SPECULAR=.45; NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz); EMISSION=ALBEDO*gi(wp,N,n)*vk.b+gi_spec(wp,normalize(wp-CAMERA_POSITION_WORLD),N,ROUGHNESS,.04); }
