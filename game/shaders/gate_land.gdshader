shader_type spatial;
render_mode diffuse_burley, specular_disabled;
// The open land in front of the gate: dry grass on low rises, a trodden road. COLOR.r = road
uniform sampler2D m_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D g_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable;
varying vec3 wp;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; }
void fragment(){
	float n1=texture(noise_t,wp.xz*.011).r,n2=texture(noise_t,wp.xz*.047).g,n3=texture(noise_t,wp.xz*.31).b; vec3 g=texture(m_d,wp.xz/2.7).rgb; float l=dot(g,vec3(.33)); vec3 d=texture(g_d,wp.xz/2.3).rgb; d=mix(vec3(dot(d,vec3(.33))),d,.55)*vec3(1.35,1.32,1.22);
	vec3 a=mix(vec3(.30,.245,.105),vec3(.155,.175,.062),smoothstep(.42,.60,n1*.6+n2*.4)); a=mix(a,vec3(.33,.20,.075),smoothstep(.60,.72,n2)*.5); a*=mix(.55,1.5,smoothstep(.02,.30,l))*mix(.8,1.15,n3);
	float r=smoothstep(.35,.65,COLOR.r+(n3-.5)*.5+(n2-.5)*.3); ALBEDO=mix(a,d*mix(.75,1.1,n2),r); ROUGHNESS=1.; EMISSION=ALBEDO*vec3(.36,.42,.50)*mix(.75,1.,NORMAL.y); }
