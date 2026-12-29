shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Wasps: small dark strokes on uneven orbits. INSTANCE_CUSTOM = random numbers. angry 0 = around the nest, 1 = around the head of the player
uniform vec3 nest; uniform vec3 prey; uniform float angry=0.; varying float body;
void vertex(){
	float t=TIME*(1.1+INSTANCE_CUSTOM.x*1.6)*(1.+angry*1.4)+INSTANCE_CUSTOM.y*40.; float r=mix(.35+INSTANCE_CUSTOM.z*1.1,.35+INSTANCE_CUSTOM.z*.7,angry);
	vec3 o=vec3(sin(t*1.7+INSTANCE_CUSTOM.w*6.)*r,sin(t*2.3+INSTANCE_CUSTOM.x*9.)*.45*r+.06*sin(t*11.),cos(t*1.3+INSTANCE_CUSTOM.z*5.)*r); vec3 c=mix(nest,prey,angry*smoothstep(0.,.5,angry-INSTANCE_CUSTOM.w*.4));
	vec3 d=normalize(vec3(cos(t*1.7),.2*cos(t*2.3),-sin(t*1.3))+.001); vec3 p=c+o; vec3 v=normalize(CAMERA_POSITION_WORLD-p); vec3 s=normalize(cross(d,v)); body=UV.x;
	VERTEX=(inverse(MODEL_MATRIX)*vec4(p+d*VERTEX.x*.022+s*VERTEX.y*.0075*(1.+.8*step(.5,fract(TIME*37.+INSTANCE_CUSTOM.x))),1.)).xyz; }
void fragment(){ float b=step(.5,fract(body*3.)); ALBEDO=mix(vec3(.012,.009,.006),vec3(.10,.028,.010),b); }
