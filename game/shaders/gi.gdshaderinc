// Light that was worked out before the game starts: sky, sun bounce and fires, stored on a 3D grid.
global uniform sampler3D gi_col; global uniform sampler3D gi_dir; global uniform sampler2D ground_mask;
global uniform vec3 gi_lo; global uniform vec3 gi_size; global uniform float gi_gain;
vec3 gi(vec3 p,vec3 n,vec3 off_){
	vec3 u=(p+off_*.55-gi_lo)/gi_size; vec4 c=textureLod(gi_col,u,0.); vec3 d=textureLod(gi_dir,u,0.).xyz*2.-1.;
	float k=max(0.,1.+1.6*dot(d,n)); return c.rgb*c.rgb*gi_gain*k; }
float cave_open(vec3 p){ return smoothstep(.02,.30,textureLod(gi_col,(p-gi_lo)/gi_size,0.).a); }
vec4 gmask(vec3 p){ return texture(ground_mask,(p.xz-gi_lo.xz)/gi_size.xz); }
float path_at(vec3 p){ return gmask(p).r; }
float wet_at(vec3 p){ return gmask(p).g*smoothstep(3.,.2,p.y)+gmask(p).b; }
