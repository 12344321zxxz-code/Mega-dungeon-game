shader_type canvas_item;
// The picture curve: coloured shadows, soft highlights, a little grain and darkening at the edges
uniform sampler2D scr:hint_screen_texture,filter_nearest; uniform float grain=.020; uniform float edge=.34; uniform float mood=1.;
float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void fragment(){ vec3 c=texture(scr,SCREEN_UV).rgb; float l=dot(c,vec3(.30,.59,.11));
	float sat=max(c.r,max(c.g,c.b))-min(c.r,min(c.g,c.b)); c=mix(l*vec3(.80,1.03,1.18),c,clamp(smoothstep(.02,.20,l)+smoothstep(.05,.16,sat)*.6,0.,1.)); // darkness is blue-green, not brown
	vec3 sh=vec3(.90,1.00,1.08),hi=vec3(1.05,1.00,.93); vec3 t=mix(sh,hi,smoothstep(.10,.68,l)); c*=mix(vec3(1.),t,mood); c=mix(vec3(l),c,mix(.98,1.12,smoothstep(.05,.5,l)));
	c+=vec3(.006,.010,.013)*mood*.7*(1.-smoothstep(0.,.18,l)); c=c*c*(3.-2.*c)*.22+c*.78; vec2 q=(SCREEN_UV-.5)*vec2(1.05,1.); c*=1.-edge*smoothstep(.12,.62,dot(q,q)*1.6);
	c+=(h(SCREEN_UV*vec2(1931.,1087.)+fract(TIME))-.5)*grain*(1.-l*.6); COLOR=vec4(c,1.); }
