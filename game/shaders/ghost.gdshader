shader_type spatial;
render_mode blend_add, unshaded, depth_prepass_alpha, shadows_disabled;
// The dead: only edges and folds shine, the inside is empty. "fade" 0..1, "stir" shakes them.
uniform sampler2D tex:source_color,filter_linear_mipmap; uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable; uniform vec3 glow:source_color=vec3(.36,.62,.82);
instance uniform float fade=1.; instance uniform float stir=0.;
varying vec3 wp;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; float a=TIME*23.+wp.y*31.; VERTEX+=vec3(sin(a),0.,cos(a*1.3))*.05*stir*texture(noise_t,vec2(wp.y*.7,TIME*1.7)).r; }
void fragment(){ float e=pow(1.-abs(dot(NORMAL,VIEW)),2.); float t=dot(texture(tex,UV).rgb,vec3(.4)); float n=texture(noise_t,wp.xz*.5+vec2(0.,wp.y*.6-TIME*.06)).r; float low=smoothstep(.02,.75,wp.y-.0); ALBEDO=glow*(e*1.1+t*.55)*mix(.35,1.25,n)*fade; ALPHA=clamp((e*.8+t*.5+.10)*fade*mix(.25,1.,low),0.,1.); }
