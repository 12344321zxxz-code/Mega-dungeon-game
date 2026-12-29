shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Cold slate cliff with lichen, and trodden ground. World-projected scans in two sizes.
uniform sampler2D a_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D a_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D b_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D b_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D g_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D g_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D m_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D m_n:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable;
uniform vec3 rock_a=vec3(.200,.208,.205); uniform vec3 rock_b=vec3(.310,.302,.272); uniform vec3 rock_c=vec3(.285,.245,.185); uniform vec3 iron=vec3(.185,.105,.062); uniform sampler2D l_d:source_color,filter_linear_mipmap_anisotropic,repeat_enable; uniform sampler2D leaf_mask:filter_linear,hint_default_black; uniform vec4 leaf_box=vec4(0.,0.,1.,1.);
varying vec3 wp; varying vec3 wn;
#include "gi.gdshaderinc"
void vertex(){ wp=VERTEX; wn=NORMAL; }
vec3 un(vec3 n){ return n*2.-1.; }
void tri(sampler2D d,sampler2D nm,vec3 p,vec3 w,out vec3 c,out vec3 nn){ vec2 a=p.zy*vec2(1.,-1.),b=p.xz,e=p.xy*vec2(1.,-1.); c=texture(d,a).rgb*w.x+texture(d,b).rgb*w.y+texture(d,e).rgb*w.z; vec3 x=un(texture(nm,a).rgb),y=un(texture(nm,b).rgb),z=un(texture(nm,e).rgb); nn=vec3(0.,x.y,x.x)*w.x+vec3(y.x,0.,-y.y)*w.y+vec3(z.x,z.y,0.)*w.z; }
void fragment(){
	vec3 n=normalize(wn); vec3 w=pow(abs(n),vec3(6.)); w/=w.x+w.y+w.z; float dist=length(VERTEX);
	float n1=texture(noise_t,wp.xz*.019+wp.yy*.013).r,n2=texture(noise_t,(wp.xz+wp.yy*.8)*.083).g,n3=texture(noise_t,(wp.xz+wp.yy)*.37).b;
	vec3 c1,b1,c2,b2,c3,b3; tri(a_d,a_n,wp/3.1,w,c1,b1); vec3 r=vec3(wp.x*.8-wp.z*.6,wp.y,wp.x*.6+wp.z*.8); tri(b_d,b_n,wp/5.3+.37,w,c2,b2);
	float mixk=smoothstep(.42,.58,n2*.6+n1*.4); vec3 c=mix(c1,c2,mixk); vec3 bb=mix(b1,b2,mixk); float l=dot(c,vec3(.33));
	float nk=1.-smoothstep(4.,11.,dist); if(nk>0.){ tri(a_d,a_n,wp/.83+1.7,w,c3,b3); float l3=dot(c3,vec3(.33)); l*=mix(1.,mix(.6,1.6,smoothstep(.02,.14,l3)),nk*.7); bb+=b3*nk*.6; }
	float bed=texture(noise_t,vec2((wp.y+.11*wp.x)*.041+n1*.05,.3)).r; vec3 tone=mix(rock_a,rock_b,smoothstep(.35,.65,bed)); tone=mix(tone,rock_c,smoothstep(.50,.66,n1*.7+n2*.3)*.6); vec3 rc=tone*mix(.42,1.75,smoothstep(.010,.15,l));
	float st=smoothstep(.47,.60,texture(noise_t,vec2((wp.x+wp.z)*.047,wp.y*.0045)).g*.75+texture(noise_t,vec2((wp.x-wp.z)*.21,wp.y*.012)).r*.25)*(1.-abs(n.y)); rc*=mix(1.,.34,st*.85); float ir=smoothstep(.52,.66,texture(noise_t,vec2((wp.x*1.1-wp.z)*.031+.4,wp.y*.006)).b*.8+n2*.2)*(1.-abs(n.y)); rc=mix(rc,iron*mix(.45,1.7,smoothstep(.01,.15,l)),ir*.42*(1.-st*.7));
	float li=smoothstep(.60,.70,n2*.8+n3*.2)*smoothstep(.10,.55,n.y+n3*.2)*.55; rc=mix(rc,vec3(.300,.310,.265)*mix(.6,1.2,l*5.),li*.55); float yel=smoothstep(.62,.72,n3)*li; rc=mix(rc,vec3(.33,.27,.10),yel*.5);
	float inside=1.-cave_open(wp+n*.7); vec2 uv=wp.xz; vec3 gc=texture(g_d,uv/2.3).rgb; gc=mix(vec3(dot(gc,vec3(.33))),gc,.55)*vec3(1.35,1.32,1.22); vec3 gn=un(texture(g_n,uv/2.3).rgb); vec3 mc=texture(m_d,uv/1.9).rgb; mc=mix(vec3(dot(mc,vec3(.33))),mc,.6)*vec3(.62,.72,.48); vec3 mn=un(texture(m_n,uv/1.9).rgb);
	float path=path_at(wp); float gm=clamp(smoothstep(.40,.60,n2*.6+n3*.4)-path*1.2-inside,0.,1.); vec3 gg=mix(gc*mix(.75,1.1,n2),mc,gm); vec3 gb=mix(gn,mn,gm);
	float flatg=smoothstep(.70,.86,n.y+(n2-.5)*.22); float mo=smoothstep(.30,.75,n.y+(n3-.5)*.9)*smoothstep(.46,.62,n2)*(1.-inside); rc=mix(rc,mc*1.05,mo*.8);
	float lv=texture(leaf_mask,(wp.xz-leaf_box.xy)/leaf_box.zw).r; lv=smoothstep(.25,.6,lv+(n3-.5)*.5)*flatg; vec3 lc=texture(l_d,uv/1.35).rgb*vec3(1.05,.92,.80); gg=mix(gg,lc,lv); vec3 col=mix(rc,gg,flatg); vec3 bump=mix(bb,vec3(gb.x,0.,-gb.y),flatg); float wet=clamp(path*.35*n2*1.6+st*.35*(1.-flatg),0.,1.); col*=mix(1.,.62,wet);
	vec3 N=normalize(n+bump*1.05); NORMAL=normalize((VIEW_MATRIX*vec4(N,0.)).xyz); ALBEDO=col; ROUGHNESS=mix(.88,.38,wet); SPECULAR=.4; float cav=mix(.5,1.,smoothstep(.0,.10,mix(l,.2,flatg)));
	EMISSION=col*gi(wp,N,n)*cav+gi_spec(wp,normalize(wp-CAMERA_POSITION_WORLD),N,ROUGHNESS,.04)*cav; }
