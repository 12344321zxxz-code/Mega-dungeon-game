shader_type sky;
uniform sampler2D noise_t:filter_linear_mipmap,repeat_enable;
void sky(){
	float u=max(EYEDIR.y,0.); float k=pow(1.-u,3.); vec3 c=mix(vec3(.24,.40,.72),vec3(.80,.80,.76),k)*.95;
	float s=max(dot(EYEDIR,LIGHT0_DIRECTION),0.); c+=LIGHT0_COLOR*(pow(s,6.)*.10+pow(s,60.)*.25+smoothstep(.9994,.9998,s)*18.);
	vec2 p=EYEDIR.xz/(EYEDIR.y+.18)*.16; float n=texture(noise_t,p+vec2(TIME*.0006,0.)).r*.6+texture(noise_t,p*2.7+.3).g*.28+texture(noise_t,p*7.).b*.12;
	float cl=smoothstep(.47,.70,n)*smoothstep(.0,.16,EYEDIR.y); float th=smoothstep(.50,.85,n); vec3 cc=mix(vec3(1.05,1.0,.93),vec3(.50,.54,.62),th)*(1.+pow(s,8.)*.6);
	COLOR=mix(c,cc,cl*.85)*(EYEDIR.y<0.?.6:1.);
}
