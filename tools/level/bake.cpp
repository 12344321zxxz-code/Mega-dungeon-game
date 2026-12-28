// Light bake on a voxel grid: sky, sun, fires, three bounces. g++ -O3 -march=native -fopenmp
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <cstring>
#include <algorithm>
using namespace std; typedef unsigned char u8;
struct V3{float x,y,z;}; static inline V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static inline V3 operator*(V3 a,float s){return{a.x*s,a.y*s,a.z*s};} static inline V3 mul(V3 a,V3 b){return{a.x*b.x,a.y*b.y,a.z*b.z};} static inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
int nx,ny,nz; float X0,Y0,Z0,R; vector<u8> S; // 0 air, else material
int px,py,pz; float PX,PY,PZ,PR; vector<V3> L0; vector<V3> L1; vector<float> open_;
static inline u8 at(int x,int y,int z){ if(x<0||z<0||x>=nx||z>=nz||y>=ny) return 0; if(y<0) return 1; return S[((size_t)y*nz+z)*nx+x]; }
// walk the grid. returns distance (or -1 = sky), cell hit and face
static float trace(V3 o,V3 d,float maxd,int*c,int*face){
  float ox=(o.x-X0)/R+.5f,oy=(o.y-Y0)/R+.5f,oz=(o.z-Z0)/R+.5f; int i=floorf(ox),j=floorf(oy),k=floorf(oz); int si=d.x>0?1:-1,sj=d.y>0?1:-1,sk=d.z>0?1:-1;
  float dx=fabsf(1/(d.x+1e-9f)),dy=fabsf(1/(d.y+1e-9f)),dz=fabsf(1/(d.z+1e-9f)); float tx=(d.x>0?i+1-ox:ox-i)*dx,ty=(d.y>0?j+1-oy:oy-j)*dy,tz=(d.z>0?k+1-oz:oz-k)*dz; float t=0,m=maxd/R; int f=0;
  while(t<m){ if(tx<ty&&tx<tz){i+=si;t=tx;tx+=dx;f=0;} else if(ty<tz){j+=sj;t=ty;ty+=dy;f=1;} else {k+=sk;t=tz;tz+=dz;f=2;}
    if(j>=ny||i<0||k<0||i>=nx||k>=nz) return -1; if(at(i,j,k)){ if(c){c[0]=i;c[1]=j;c[2]=k;} if(face)*face=f; return t*R; } } return maxd; }
V3 sun,sunc,skz,skh; struct Fire{V3 p,c;float r;}; vector<Fire> fires;
static V3 sky(V3 d){ float u=max(0.f,d.y); float k=powf(1-u,3.0f); V3 s=skz*(1-k)+skh*k; float g=max(0.f,dot(d,sun)); s=s+sunc*(.045f*powf(g,6)); return d.y<-.05?s*.25f:s; }
static V3 sampleP(V3 p,V3 n){ float x=(p.x-PX)/PR,y=(p.y-PY)/PR,z=(p.z-PZ)/PR; int i=max(0,min(px-2,(int)floorf(x))),j=max(0,min(py-2,(int)floorf(y))),k=max(0,min(pz-2,(int)floorf(z))); float a=min(1.f,max(0.f,x-i)),b=min(1.f,max(0.f,y-j)),c=min(1.f,max(0.f,z-k)); V3 r={0,0,0};
  for(int q=0;q<8;q++){ int ii=i+(q&1),jj=j+((q>>1)&1),kk=k+(q>>2); float w=((q&1)?a:1-a)*(((q>>1)&1)?b:1-b)*((q>>2)?c:1-c); size_t id=((size_t)jj*pz+kk)*px+ii; float kd=max(0.f,1+1.6f*dot(L1[id],n)); r=r+L0[id]*(w*kd);} return r; }
int main(int ac,char**av){ FILE*f=fopen(av[1],"rb"); float h[16]; if(fread(h,4,16,f)!=16)return 1; nx=h[0];ny=h[1];nz=h[2];X0=h[3];Y0=h[4];Z0=h[5];R=h[6]; PX=h[7];PY=h[8];PZ=h[9];PR=h[10];px=h[11];py=h[12];pz=h[13]; int nf=h[14]; int RAYS=h[15];
  float s[12]; if(fread(s,4,12,f)!=12)return 1; sun={s[0],s[1],s[2]};sunc={s[3],s[4],s[5]};skz={s[6],s[7],s[8]};skh={s[9],s[10],s[11]};
  for(int i=0;i<nf;i++){ float q[7]; if(fread(q,4,7,f)!=7)return 1; fires.push_back({{q[0],q[1],q[2]},{q[3],q[4],q[5]},q[6]}); }
  S.resize((size_t)nx*ny*nz); if(fread(S.data(),1,S.size(),f)!=S.size())return 1; fclose(f);
  V3 alb[8]={{0,0,0},{.42f,.38f,.30f},{.20f,.19f,.10f},{.34f,.31f,.26f},{.20f,.14f,.09f},{.3f,.27f,.22f},{.1f,.1f,.1f},{.3f,.3f,.3f}};
  size_t N=(size_t)px*py*pz; L0.assign(N,{0,0,0});L1.assign(N,{0,0,0});open_.assign(N,0); vector<u8> solid(N);
  // sun at every surface cell face is asked often: remember it (0 unknown,1 dark,2 lit)
  vector<u8> sv((size_t)nx*ny*nz,0);
  #pragma omp parallel for schedule(dynamic,2)
  for(int j=0;j<py;j++)for(int k=0;k<pz;k++)for(int i=0;i<px;i++){ V3 p={PX+i*PR,PY+j*PR,PZ+k*PR}; solid[((size_t)j*pz+k)*px+i]=at((int)floorf((p.x-X0)/R+.5f),(int)floorf((p.y-Y0)/R+.5f),(int)floorf((p.z-Z0)/R+.5f))!=0; }
  vector<V3> dirs(RAYS); for(int i=0;i<RAYS;i++){ float y=1-2*(i+.5f)/RAYS,r=sqrtf(1-y*y),a=i*2.399963f; dirs[i]={r*cosf(a),y,r*sinf(a)}; }
  for(int b=0;b<4;b++){ vector<V3> n0(N,{0,0,0}),n1(N,{0,0,0});
    #pragma omp parallel for schedule(dynamic,1)
    for(int j=0;j<py;j++)for(int k=0;k<pz;k++)for(int i=0;i<px;i++){ size_t id=((size_t)j*pz+k)*px+i; if(solid[id])continue; V3 p={PX+i*PR,PY+j*PR,PZ+k*PR}; V3 sum={0,0,0},dir={0,0,0}; float op=0,lw=0; float rot=((i*73+j*151+k*283)%97)/97.f*6.2832f; float cr=cosf(rot),sr=sinf(rot);
      for(auto d0:dirs){ V3 d={d0.x*cr-d0.z*sr,d0.y,d0.x*sr+d0.z*cr}; int c[3],fc=0; float t=trace(p,d,220,c,&fc); V3 e;
        if(t<0){ e=sky(d); op+=1; }
        else { V3 q=p+d*t; V3 n={0,0,0}; if(fc==0)n.x=d.x>0?-1:1; else if(fc==1)n.y=d.y>0?-1:1; else n.z=d.z>0?-1:1;
          // softer normal from the neighbours
          V3 g={0,0,0}; for(int a=-1;a<=1;a++)for(int bb=-1;bb<=1;bb++)for(int cc=-1;cc<=1;cc++) if(!at(c[0]+a,c[1]+bb,c[2]+cc)) g=g+V3{(float)a,(float)bb,(float)cc}; float gl=sqrtf(dot(g,g)); if(gl>.1f) n=g*(1/gl);
          u8 m=at(c[0],c[1],c[2]); V3 A=alb[m&7]; V3 in={0,0,0}; float nl=dot(n,sun);
          V3 qo=q+n*(R*.9f); if(nl>0){ size_t sid=((size_t)max(c[1],0)*nz+c[2])*nx+c[0]; u8 v=c[1]<0?1:sv[sid]; if(!v){ v=trace(qo,sun,300,0,0)<0?2:1; sv[sid]=v; } if(v==2) in=in+sunc*nl; }
          for(auto&F:fires){ V3 l=F.p+q*-1; float d2=dot(l,l); if(d2<F.r*F.r){ float dl=sqrtf(d2)+1e-3f; V3 ld=l*(1/dl); float nk=max(0.f,dot(n,ld)); if(nk>0){ float tt=trace(qo,ld,dl,0,0); if(tt<0||tt>=dl-.7f){ float fall=1-d2/(F.r*F.r); in=in+F.c*(nk*fall*fall/(d2+.25f)); } } } }
          if(b) in=in+sampleP(qo,n);
          e=mul(A,in); if(t<.3f) e=e*.8f; }
        float l=e.x*.3f+e.y*.6f+e.z*.1f; sum=sum+e; dir=dir+d*l; lw+=l; }
      n0[id]=sum*(1.f/RAYS); n1[id]=lw>1e-6f?dir*(1/lw):V3{0,0,0}; open_[id]=op/RAYS; }
    // spread into walls so nothing dark leaks out of the rock
    vector<u8> ok(N); for(size_t i=0;i<N;i++)ok[i]=!solid[i];
    for(int it=0;it<3;it++){ vector<u8> o2=ok; 
      #pragma omp parallel for
      for(int j=0;j<py;j++)for(int k=0;k<pz;k++)for(int i=0;i<px;i++){ size_t id=((size_t)j*pz+k)*px+i; if(ok[id])continue; V3 a={0,0,0},bv={0,0,0}; float w=0,oo=0; for(int dj=-1;dj<=1;dj++)for(int dk=-1;dk<=1;dk++)for(int di=-1;di<=1;di++){ int ii=i+di,jj=j+dj,kk=k+dk; if(ii<0||jj<0||kk<0||ii>=px||jj>=py||kk>=pz)continue; size_t q=((size_t)jj*pz+kk)*px+ii; if(!ok[q])continue; float ww=1.f/(di*di+dj*dj+dk*dk); a=a+n0[q]*ww; bv=bv+n1[q]*ww; oo+=open_[q]*ww; w+=ww; } if(w>0){ n0[id]=a*(1/w); n1[id]=bv*(1/w); open_[id]=oo/w; o2[id]=1; } } ok.swap(o2); }
    L0.swap(n0);L1.swap(n1); fprintf(stderr,"bounce %d\n",b); }
  f=fopen(av[2],"wb"); for(size_t i=0;i<N;i++){ float q[7]={L0[i].x,L0[i].y,L0[i].z,open_[i],L1[i].x,L1[i].y,L1[i].z}; fwrite(q,4,7,f);} fclose(f); }
