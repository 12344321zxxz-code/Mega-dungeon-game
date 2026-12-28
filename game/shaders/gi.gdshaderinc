// Light that was worked out before the game starts: sky, sun bounce and fires, stored on a 3D grid.
global uniform sampler3D gi_col; global uniform sampler3D gi_dir; global uniform sampler2D ground_mask;
global uniform vec3 gi_lo; global uniform vec3 gi_size; global uniform float gi_gain; global uniform vec3 gi_floor; // weakest light that is left in the dark
vec3 gi(vec3 p,vec3 n,vec3 off_){
	vec3 u=(p+off_*.55-gi_lo)/gi_size; vec4 c=textureLod(gi_col,u,0.); vec3 d=textureLod(gi_dir,u,0.).xyz*2.-1.;
	float k=max(0.,1.+1.6*dot(d,n)); return c.rgb*c.rgb*gi_gain*k+gi_floor*(.65+.35*n.y); }
// soft mirror: what the grid holds in the mirrored direction. wet stone shines, dry stone does not
vec3 gi_spec(vec3 p,vec3 v,vec3 n,float ro_,float f0){ vec3 r=reflect(v,n); vec3 u=(p+n*.35+r*mix(1.4,.6,ro_)-gi_lo)/gi_size; vec3 c=textureLod(gi_col,u,0.).rgb; vec3 d=textureLod(gi_dir,u,0.).xyz*2.-1.; float w=max(0.,1.+2.4*dot(d,r)); float f=f0+(1.-f0)*pow(clamp(1.-dot(-v,n),0.,1.),5.)*(1.-ro_); return c*c*gi_gain*w*f*pow(1.-ro_,1.3)*2.6; }
float cave_open(vec3 p){ return smoothstep(.02,.30,textureLod(gi_col,(p-gi_lo)/gi_size,0.).a); }
vec4 gmask(vec3 p){ return texture(ground_mask,(p.xz-gi_lo.xz)/gi_size.xz); }
float path_at(vec3 p){ return gmask(p).r; }
float wet_at(vec3 p){ return gmask(p).g*smoothstep(3.,.2,p.y)+gmask(p).b; }
