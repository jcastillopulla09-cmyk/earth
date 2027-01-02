// Motor de efectos volumetricos: humo 3D (MAC + multigrid), raymarching, llamas, Tierra con atmosfera, nubes.
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstring>
#include <cstdint>
#include <omp.h>
using namespace std; typedef vector<float> VF;
struct V3{float x,y,z; V3(float a=0,float b=0,float c=0):x(a),y(b),z(c){} V3 operator+(V3 o)const{return{x+o.x,y+o.y,z+o.z};} V3 operator-(V3 o)const{return{x-o.x,y-o.y,z-o.z};} V3 operator*(float k)const{return{x*k,y*k,z*k};} V3 operator*(V3 o)const{return{x*o.x,y*o.y,z*o.z};}};
static inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline float len(V3 a){return sqrtf(dot(a,a));} static inline V3 nrm(V3 a){return a*(1.f/(len(a)+1e-20f));}
static inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float mixf(float a,float b,float t){return a+(b-a)*t;} static inline V3 mix(V3 a,V3 b,float t){return a+(b-a)*t;}
static inline float ss(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static const float*NT;static int NN;          // ruido 3D periodico
extern "C" void set_noise(const float*p,int n){NT=p;NN=n;}
static inline float tx(float x,float y,float z){ // coordenadas en celdas, periodico
  float fx=floorf(x),fy=floorf(y),fz=floorf(z);int m=NN-1;int i=((int)fx)&m,j=((int)fy)&m,k=((int)fz)&m;float a=x-fx,b=y-fy,c=z-fz;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);int i1=(i+1)&m,j1=(j+1)&m,k1=(k+1)&m;
  const float*p=NT;int n=NN;auto g=[&](int I,int J,int K){return p[(size_t)(K*n+J)*n+I];};
  float c0=mixf(mixf(g(i,j,k),g(i1,j,k),a),mixf(g(i,j1,k),g(i1,j1,k),a),b),c1=mixf(mixf(g(i,j,k1),g(i1,j,k1),a),mixf(g(i,j1,k1),g(i1,j1,k1),a),b);return mixf(c0,c1,c);}
// ================================================================ fluido
struct Lv{int nx,ny,nz;VF p,r,t;};
struct Sim{int nx,ny,nz;float dx;V3 o;VF u,v,w,d,T,a,b,div;vector<Lv>mg;size_t N;};
#define ID(i,j,k) ((size_t)(i)+(size_t)S.nx*((size_t)(j)+(size_t)S.ny*(k)))
static inline float smp(const VF&f,int nx,int ny,int nz,float x,float y,float z){x=cl(x,0,nx-1.001f);y=cl(y,0,ny-1.001f);z=cl(z,0,nz-1.001f);int i=x,j=y,k=z;float a=x-i,b=y-j,c=z-k;size_t q=(size_t)i+(size_t)nx*(j+(size_t)ny*k),Y=nx,Z=(size_t)nx*ny;const float*p=&f[q];
  return mixf(mixf(mixf(p[0],p[1],a),mixf(p[Y],p[Y+1],a),b),mixf(mixf(p[Z],p[Z+1],a),mixf(p[Z+Y],p[Z+Y+1],a),b),c);}
static inline float smpc(const VF&f,int nx,int ny,int nz,float x,float y,float z,float&lo,float&hi){x=cl(x,0,nx-1.001f);y=cl(y,0,ny-1.001f);z=cl(z,0,nz-1.001f);int i=x,j=y,k=z;float a=x-i,b=y-j,c=z-k;size_t q=(size_t)i+(size_t)nx*(j+(size_t)ny*k),Y=nx,Z=(size_t)nx*ny;const float*p=&f[q];
  float e[8]={p[0],p[1],p[Y],p[Y+1],p[Z],p[Z+1],p[Z+Y],p[Z+Y+1]};lo=hi=e[0];for(int m=1;m<8;m++){lo=min(lo,e[m]);hi=max(hi,e[m]);}
  return mixf(mixf(mixf(e[0],e[1],a),mixf(e[2],e[3],a),b),mixf(mixf(e[4],e[5],a),mixf(e[6],e[7],a),b),c);}
static float TURB=0,TWL=12;extern "C" void set_turb(float a,float w){TURB=a;TWL=w;}
extern "C" void*sim_new(int nx,int ny,int nz,float dx,float ox,float oy,float oz){Sim*s=new Sim;s->nx=nx;s->ny=ny;s->nz=nz;s->dx=dx;s->o=V3(ox,oy,oz);s->N=(size_t)nx*ny*nz;for(VF*f:{&s->u,&s->v,&s->w,&s->d,&s->T,&s->a,&s->b,&s->div})f->assign(s->N,0.f);
  int a=nx,b=ny,c=nz;while(1){Lv l;l.nx=a;l.ny=b;l.nz=c;size_t n=(size_t)a*b*c;l.p.assign(n,0);l.r.assign(n,0);l.t.assign(n,0);s->mg.push_back(move(l));if(a%2||b%2||c%2||min(a,min(b,c))<=6)break;a/=2;b/=2;c/=2;}return s;}
extern "C" void sim_free(void*p){delete(Sim*)p;} extern "C" float*sim_dens(void*p){return((Sim*)p)->d.data();} extern "C" float*sim_vel(void*p,int c){Sim*s=(Sim*)p;return c==0?s->u.data():c==1?s->v.data():s->w.data();}
static void smooth_(Lv&L,int it){int nx=L.nx,ny=L.ny,nz=L.nz;size_t Y=nx,Z=(size_t)nx*ny;float*p=L.p.data();const float*r=L.r.data();
  for(int q=0;q<it*2;q++){int col=q&1;
#pragma omp parallel for schedule(static)
   for(int k=0;k<nz;k++)for(int j=0;j<ny;j++){size_t o=(size_t)nx*(j+(size_t)ny*k);for(int i=(j+k+col)&1;i<nx;i+=2){size_t c=o+i;float s=0;float dg=6;s+=i>0?p[c-1]:0;s+=i<nx-1?p[c+1]:0;s+=j>0?p[c-Y]:0;s+=j<ny-1?p[c+Y]:0;if(k>0)s+=p[c-Z];else dg-=1;s+=k<nz-1?p[c+Z]:0;p[c]+=1.15f*((s-r[c])/dg-p[c]);}}}}
static void resid(Lv&L){int nx=L.nx,ny=L.ny,nz=L.nz;size_t Y=nx,Z=(size_t)nx*ny;float*p=L.p.data();
#pragma omp parallel for schedule(static)
  for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t c=(size_t)i+nx*(j+(size_t)ny*k);float s=0,dg=6;s+=i>0?p[c-1]:0;s+=i<nx-1?p[c+1]:0;s+=j>0?p[c-Y]:0;s+=j<ny-1?p[c+Y]:0;if(k>0)s+=p[c-Z];else dg-=1;s+=k<nz-1?p[c+Z]:0;L.t[c]=L.r[c]-(s-dg*p[c]);}}
static void vcyc(vector<Lv>&M,size_t l){Lv&L=M[l];if(l+1==M.size()){smooth_(L,24);return;}smooth_(L,2);resid(L);Lv&C=M[l+1];int nx=L.nx,ny=L.ny;
#pragma omp parallel for schedule(static)
  for(int k=0;k<C.nz;k++)for(int j=0;j<C.ny;j++)for(int i=0;i<C.nx;i++){size_t c=(size_t)i+C.nx*(j+(size_t)C.ny*k);float s=0;for(int a=0;a<8;a++){size_t f=(size_t)(2*i+(a&1))+nx*((2*j+((a>>1)&1))+(size_t)ny*(2*k+(a>>2)));s+=L.t[f];}C.r[c]=s*.5f;C.p[c]=0;}
  vcyc(M,l+1);
#pragma omp parallel for schedule(static)
  for(int k=0;k<L.nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)L.p[(size_t)i+nx*(j+(size_t)ny*k)]+=smp(C.p,C.nx,C.ny,C.nz,i*.5f-.25f,j*.5f-.25f,k*.5f-.25f);
  smooth_(L,2);}
// fuentes: 14 floats: x y z rx ry rz vx vy vz dens temp fuerza ruido semilla
extern "C" void sim_step(void*P,float dt,float buoy,float damp,float diss,float cool,float conf,float windx,float windy,int ns,const float*src,float time,int cycles){
  Sim&S=*(Sim*)P;int nx=S.nx,ny=S.ny,nz=S.nz;float h=S.dx,g=dt/h;size_t Y=nx,Z=(size_t)nx*ny;
  for(int q=0;q<ns;q++){const float*e=src+14*q;int i0=max(1,(int)((e[0]-e[3]*1.6f-S.o.x)/h)),i1=min(nx-2,(int)((e[0]+e[3]*1.6f-S.o.x)/h)+1),j0=max(1,(int)((e[1]-e[4]*1.6f-S.o.y)/h)),j1=min(ny-2,(int)((e[1]+e[4]*1.6f-S.o.y)/h)+1),k0=max(0,(int)((e[2]-e[5]*1.6f-S.o.z)/h)),k1=min(nz-2,(int)((e[2]+e[5]*1.6f-S.o.z)/h)+1);
#pragma omp parallel for
    for(int k=k0;k<=k1;k++)for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float x=S.o.x+(i+.5f)*h,y=S.o.y+(j+.5f)*h,z=S.o.z+(k+.5f)*h;float a=(x-e[0])/e[3],b=(y-e[1])/e[4],c=(z-e[2])/e[5];float m=exp(-(a*a+b*b+c*c)*1.4f);if(m<.02f)continue;
      float n=tx(x*1.7f+e[13]*7,y*1.7f+time*31,z*1.7f-time*53),n2=tx(x*.6f+e[13]*3+time*17,y*.6f,z*.6f+time*11);size_t I=ID(i,j,k);float f=1-exp(-e[11]*m*dt);float nn=1+e[12]*n;
      S.u[I]+=(e[6]*nn+e[12]*n2*4-S.u[I])*f;S.v[I]+=(e[7]*nn+e[12]*n*4-S.v[I])*f;S.w[I]+=(e[8]*nn+e[12]*n2*3-S.w[I])*f;S.d[I]=min(3.f,S.d[I]+e[9]*m*dt*max(0.f,1+.9f*n+.7f*n2));S.T[I]=max(S.T[I],e[10]*m);}}
  // confinamiento de vorticidad + flotabilidad
  {VF&c=S.a;
#pragma omp parallel for
   for(int k=1;k<nz-1;k++)for(int j=1;j<ny-1;j++)for(int i=1;i<nx-1;i++){size_t I=ID(i,j,k);float wx=S.w[I+Y]-S.w[I-Y]-S.v[I+Z]+S.v[I-Z],wy=S.u[I+Z]-S.u[I-Z]-S.w[I+1]+S.w[I-1],wz=S.v[I+1]-S.v[I-1]-S.u[I+Y]+S.u[I-Y];c[I]=.5f*sqrtf(wx*wx+wy*wy+wz*wz);}
#pragma omp parallel for
   for(int k=2;k<nz-2;k++)for(int j=2;j<ny-2;j++)for(int i=2;i<nx-2;i++){size_t I=ID(i,j,k);if(S.d[I]>.004f||S.T[I]>.004f){float X=c[I+1]-c[I-1],Q=c[I+Y]-c[I-Y],R=c[I+Z]-c[I-Z];float l=1.f/(sqrtf(X*X+Q*Q+R*R)+1e-4f);X*=l;Q*=l;R*=l;float wx=.5f*(S.w[I+Y]-S.w[I-Y]-S.v[I+Z]+S.v[I-Z]),wy=.5f*(S.u[I+Z]-S.u[I-Z]-S.w[I+1]+S.w[I-1]),wz=.5f*(S.v[I+1]-S.v[I-1]-S.u[I+Y]+S.u[I-Y]);
     S.b[I]=conf*dt*(Q*wz-R*wy);S.div[I]=conf*dt*(R*wx-X*wz);S.mg[0].t[I]=conf*dt*(X*wy-Q*wx)+buoy*S.T[I]*dt-.25f*S.d[I]*dt;
     if(TURB>0){float s=1.f/TWL,px=i*h*s,py=j*h*s,pz=k*h*s;float am=TURB*dt*min(1.f,S.d[I]*2+S.T[I]);float q=time*.35f;S.b[I]+=am*(tx(px+q,py,pz+7)+.6f*tx(px*2.3f,py*2.3f+q*2,pz*2.3f));S.div[I]+=am*(tx(px+31,py+q,pz)+.6f*tx(px*2.3f+17,py*2.3f,pz*2.3f+q*2));S.mg[0].t[I]+=am*(tx(px,py+53,pz+q)+.6f*tx(px*2.3f+q*2,py*2.3f+29,pz*2.3f));}}else{S.b[I]=S.div[I]=S.mg[0].t[I]=0;}}
#pragma omp parallel for
   for(int k=2;k<nz-2;k++)for(int j=2;j<ny-2;j++)for(int i=2;i<nx-2;i++){size_t I=ID(i,j,k);S.u[I]+=S.b[I];S.v[I]+=S.div[I];S.w[I]+=S.mg[0].t[I];}}
  // proyeccion (celda: u en cara i-1/2, etc.)
  Lv&L=S.mg[0];
#pragma omp parallel for
  for(int j=0;j<ny;j++)for(int i=0;i<nx;i++)S.w[ID(i,j,0)]=0;
#pragma omp parallel for
  for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t I=ID(i,j,k);L.r[I]=(i<nx-1?S.u[I+1]:S.u[I])-S.u[I]+(j<ny-1?S.v[I+Y]:S.v[I])-S.v[I]+(k<nz-1?S.w[I+Z]:S.w[I])-S.w[I];}
  for(int c=0;c<cycles;c++)vcyc(S.mg,0);
#pragma omp parallel for
  for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t I=ID(i,j,k);if(i>0)S.u[I]-=L.p[I]-L.p[I-1];if(j>0)S.v[I]-=L.p[I]-L.p[I-Y];if(k>0)S.w[I]-=L.p[I]-L.p[I-Z];}
  // adveccion MacCormack
  auto vel=[&](float x,float y,float z){return V3(smp(S.u,nx,ny,nz,x+.5f,y,z)*g,smp(S.v,nx,ny,nz,x,y+.5f,z)*g,smp(S.w,nx,ny,nz,x,y,z+.5f)*g);};
  auto adv=[&](const VF&f,VF&out,float ox,float oy,float oz,float mul,float wind,bool sharp){
#pragma omp parallel for schedule(dynamic,2)
    for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t I=ID(i,j,k);float X=i-ox,Q=j-oy,R=k-oz;V3 a=vel(X,Q,R);V3 m=vel(X-.5f*a.x,Q-.5f*a.y,R-.5f*a.z);float lo,hi;float px=i-m.x,py=j-m.y,pz=k-m.z;float q=smpc(f,nx,ny,nz,px,py,pz,lo,hi);
      if(sharp&&hi>1e-3f){V3 b=vel(px-ox,py-oy,pz-oz);float back=smp(f,nx,ny,nz,px+b.x,py+b.y,pz+b.z);q=cl(q+.5f*(f[I]-back),lo,hi);}out[I]=q*mul+wind;}};
  VF nu(S.N),nv(S.N),nw(S.N);float dk=exp(-damp*dt);adv(S.u,nu,.5f,0,0,dk,windx*(1-dk),true);adv(S.v,nv,0,.5f,0,dk,windy*(1-dk),true);adv(S.w,nw,0,0,.5f,dk,0,true);
  adv(S.d,S.a,0,0,0,exp(-diss*dt),0,true);adv(S.T,S.b,0,0,0,exp(-cool*dt),0,false);S.u.swap(nu);S.v.swap(nv);S.w.swap(nw);S.d.swap(S.a);S.T.swap(S.b);}
// densidad a uint8, velocidad reducida a la mitad (int8, m/s*2)
extern "C" void sim_dump(void*P,uint8_t*d,int8_t*vv){Sim&S=*(Sim*)P;
#pragma omp parallel for
  for(size_t i=0;i<S.N;i++)d[i]=(uint8_t)cl(sqrtf(max(0.f,S.d[i]))*147.f+.5f,0,255);
  int nx=S.nx/2,ny=S.ny/2,nz=S.nz/2;
#pragma omp parallel for
  for(int k=0;k<nz;k++)for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){size_t I=ID(2*i,2*j,2*k),q=3*((size_t)i+nx*(j+(size_t)ny*k));vv[q]=(int8_t)cl(S.u[I]*2,-127,127);vv[q+1]=(int8_t)cl(S.v[I]*2,-127,127);vv[q+2]=(int8_t)cl(S.w[I]*2,-127,127);}}
// ================================================================ camara
struct Cam{V3 c,r,u,f;float F,cx,cy;Cam(const float*p):c(p[0],p[1],p[2]),r(p[3],p[4],p[5]),u(p[6],p[7],p[8]),f(p[9],p[10],p[11]),F(p[12]),cx(p[13]),cy(p[14]){} V3 ray(float x,float y)const{return f+r*((x-cx)/F)-u*((y-cy)/F);}};
static inline uint32_t hs(uint32_t x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
static inline float rnd(uint32_t x){return (hs(x)&0xffffff)/16777216.f;}
static inline float hg(float c,float g){float d=1+g*g-2*g*c;return (1-g*g)/(4*3.14159f*d*sqrtf(d));}
// ================================================================ humo: raymarch con sol, cielo y fuego
// par: 0 sigma,1 paso,2..4 sol dir,5..7 sol rgb,8..10 cielo rgb,11..13 suelo rgb,14 erosion,15 escala ruido,16 fase(0..1 s),17 periodo,18 zsuelo,19 ganancia fuego,20 albedo r,21 g,22 b
// luces: n x 7: x y z radio r g b
extern "C" void vol_render(const uint8_t*D8,const int8_t*VL,int nx,int ny,int nz,float dx,const float*org,const float*cam,int W,int H,const float*par,int nl,const float*luz,const float*depth,float*out,uint32_t seed){
  Cam C(cam);V3 o(org[0],org[1],org[2]);size_t N=(size_t)nx*ny*nz;VF D(N);
#pragma omp parallel for
  for(size_t i=0;i<N;i++){float q=D8[i]/147.f;D[i]=q*q;}
  float sg=par[0];V3 sun=nrm(V3(par[2],par[3],par[4])),sc(par[5],par[6],par[7]),sky(par[8],par[9],par[10]),gr(par[11],par[12],par[13]),alb(par[20],par[21],par[22]);
  int hx=nx/2,hy=ny/2,hz=nz/2;size_t hn=(size_t)hx*hy*hz;VF ts(hn),ao(hn);vector<V3>fl(hn);
  // malla media para sombras
  VF Dm(hn);
#pragma omp parallel for
  for(int k=0;k<hz;k++)for(int j=0;j<hy;j++)for(int i=0;i<hx;i++){float s=0;for(int a=0;a<8;a++)s+=D[(size_t)(2*i+(a&1))+nx*((2*j+((a>>1)&1))+(size_t)ny*(2*k+(a>>2)))];Dm[(size_t)i+hx*(j+(size_t)hy*k)]=s*.125f;}
  float h2=dx*2;
  auto tau=[&](float x,float y,float z,V3 d,float maxl,int n){float t=0,L=.7f*h2,s=0;for(int q=0;q<n&&s<maxl;q++){float m=s+L*.5f;float X=x+d.x*m/h2,Y=y+d.y*m/h2,Z=z+d.z*m/h2;if(X<0||Y<0||Z<0||X>=hx-1||Y>=hy-1||Z>=hz-1)break;t+=smp(Dm,hx,hy,hz,X,Y,Z)*L;s+=L;L*=1.13f;}return t;};
  V3 dirs[5]={V3(0,0,1),nrm(V3(1,.2,.8)),nrm(V3(-1,-.2,.8)),nrm(V3(.2,-1,.8)),nrm(V3(-.2,1,.8))};
#pragma omp parallel for schedule(dynamic,2)
  for(int k=0;k<hz;k++)for(int j=0;j<hy;j++)for(int i=0;i<hx;i++){size_t I=(size_t)i+hx*(j+(size_t)hy*k);bool near=Dm[I]>0;if(!near){for(int a=-1;a<=1&&!near;a++)for(int b=-1;b<=1&&!near;b++)for(int c=-1;c<=1&&!near;c++){int X=i+a,Y=j+b,Z=k+c;if(X>=0&&Y>=0&&Z>=0&&X<hx&&Y<hy&&Z<hz&&Dm[(size_t)X+hx*(Y+(size_t)hy*Z)]>0)near=true;}}
    if(!near)continue;ts[I]=tau(i,j,k,sun,400,26)*sg;float a=0;for(V3 d:dirs)a+=exp(-.55f*sg*tau(i,j,k,d,60,9));ao[I]=a/5;
    V3 p=o+V3((2*i+1.f)*dx,(2*j+1.f)*dx,(2*k+1.f)*dx);V3 s;for(int q=0;q<nl;q++){const float*e=luz+7*q;V3 d=V3(e[0],e[1],e[2])-p;float r=len(d);float t=tau(i,j,k,d*(1/(r+1e-3f)),r,14)*sg;float w=(.75f*exp(-t*.55f)+.25f*exp(-t*.12f))/(r*r+e[3]*e[3]);s=s+V3(e[4],e[5],e[6])*w;}fl[I]=s;}
  float ero=par[14],ns=par[15],ph=par[16],pe=par[17];float mu=0;int vx=nx/2,vy=ny/2,vz=nz/2;
  float wa=par[23],ds=par[24];      // ds: distancia de la sombra fina (m); 0 = sin ella
  auto dens=[&](V3 p,float&cr)->float{float x=(p.x-o.x)/dx-.5f,y=(p.y-o.y)/dx-.5f,z=(p.z-o.z)/dx-.5f;cr=.5f;if(x<0||y<0||z<0||x>=nx-1||y>=ny-1||z>=nz-1)return 0;
     // detalle llevado por la corriente en dos fases: deformacion de dominio + erosion tipo coliflor
     float vX=cl(x*.5f,0,vx-1.001f),vY=cl(y*.5f,0,vy-1.001f),vZ=cl(z*.5f,0,vz-1.001f);int i=vX,j=vY,k=vZ;float fa=vX-i,fb=vY-j,fc=vZ-k;V3 v;for(int m=0;m<8;m++){const int8_t*q=VL+3*((size_t)(i+(m&1))+vx*((j+((m>>1)&1))+(size_t)vy*(k+(m>>2))));float w=((m&1)?fa:1-fa)*((m&2)?fb:1-fb)*((m&4)?fc:1-fc)*.5f;v=v+V3(q[0],q[1],q[2])*w;}float out=0,nn_=0;
     for(int m=0;m<2;m++){float f=fmodf(ph+m*.5f,1.f),w=1-fabsf(2*f-1);if(w<.02f)continue;V3 c=(p-v*((f-.5f)*pe))*ns+V3(m*37.f,m*11.f,m*71.f);
       auto rt=[](V3 q){return V3(.80f*q.y+.60f*q.z,-.80f*q.x+.36f*q.y-.48f*q.z,-.60f*q.x-.48f*q.y+.64f*q.z);};c=rt(c);V3 cw=rt(c)*.42f,c2_=rt(c)*2.1f,c3_=rt(c2_)*2.05f,c4_=rt(c3_)*2.07f;      // cada octava girada: sin patron de malla
       float X=x,Y_=y,Z=z;if(wa>0){float s=wa/dx;X+=s*(tx(cw.x+9,cw.y,cw.z)+.45f*tx(c.x+3,c.y+19,c.z));Y_+=s*(tx(cw.x,cw.y+23,cw.z)+.45f*tx(c.x+41,c.y,c.z+5));Z+=s*.8f*(tx(cw.x,cw.y,cw.z+51)+.45f*tx(c.x,c.y+7,c.z+29));Z=max(Z,.01f);}
       float d=smp(D,nx,ny,nz,X,Y_,Z);if(d<.003f)continue;float n=.55f*fabsf(tx(c.x,c.y,c.z))+.38f*fabsf(tx(c2_.x,c2_.y,c2_.z))+.27f*fabsf(tx(c3_.x+9,c3_.y,c3_.z))+.16f*fabsf(tx(c4_.x+9,c4_.y,c4_.z));
       float edge=1-ss(.10f,1.30f,d);float e=d-ero*(.18f+.82f*edge)*(.62f-1.05f*n);e=min(e,d*2.2f);if(e>0){out+=w*e*1.25f;}nn_+=w*n;}
     cr=nn_;return out;};
  float st=par[1];V3 b1=o+V3(nx*dx,ny*dx,nz*dx);
#pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float*O=out+4*((size_t)y*W+x);O[0]=O[1]=O[2]=O[3]=0;V3 d=C.ray(x+.5f,y+.5f);float dl=len(d);d=d*(1/dl);
    float t0=0,t1=1e9;for(int a=0;a<3;a++){float c=a==0?C.c.x:a==1?C.c.y:C.c.z,e=a==0?d.x:a==1?d.y:d.z,lo=a==0?o.x:a==1?o.y:o.z,hi=a==0?b1.x:a==1?b1.y:b1.z;float q=1/(fabsf(e)<1e-9f?1e-9f:e);float A=(lo-c)*q,B=(hi-c)*q;if(A>B)swap(A,B);t0=max(t0,A);t1=min(t1,B);}
    if(depth)t1=min(t1,depth[(size_t)y*W+x]);if(t1<=t0)continue;float T=1;V3 L;float cs=dot(d,sun);float p0=hg(cs,.75f)*.6f+hg(cs,-.25f)*.4f,p1=hg(cs,.35f),p2=1/(4*3.14159f);
    float t=t0+st*rnd(seed*7919u+(uint32_t)(y*W+x));while(t<t1&&T>.008f){V3 p=C.c+d*t;float X=(p.x-o.x)/dx-.5f,Yy=(p.y-o.y)/dx-.5f,Zz=(p.z-o.z)/dx-.5f;float c=smp(Dm,hx,hy,hz,X*.5f-.25f,Yy*.5f-.25f,Zz*.5f-.25f);if(c<.0015f){t+=st*2.2f;continue;}
      float cr;float e=dens(p,cr);if(e>0){float hxx=X*.5f-.25f,hyy=Yy*.5f-.25f,hzz=Zz*.5f-.25f;float tt=smp(ts,hx,hy,hz,hxx,hyy,hzz)+.35f*e*sg*dx;if(ds>0){float c2;tt+=(dens(p+sun*ds,c2)*ds+dens(p+sun*(ds*2.6f),c2)*ds*1.8f)*sg*.55f;}float A=smp(ao,hx,hy,hz,hxx,hyy,hzz);int i=cl(hxx+.5f,0,hx-1),j=cl(hyy+.5f,0,hy-1),k=cl(hzz+.5f,0,hz-1);
        // interpolacion trilineal del fuego
        float fx=cl(hxx,0,hx-1.001f),fy=cl(hyy,0,hy-1.001f),fz=cl(hzz,0,hz-1.001f);int I=fx,J=fy,K=fz;float a1=fx-I,b2=fy-J,c1=fz-K;V3 F;for(int m=0;m<8;m++){float w=((m&1)?a1:1-a1)*((m&2)?b2:1-b2)*((m&4)?c1:1-c1);F=F+fl[(size_t)(I+(m&1))+hx*((J+((m>>1)&1))+(size_t)hy*(K+(m>>2)))]*w;}
        float powder=(1-.45f*exp(-e*sg*7.f))*cl(.62f+.95f*cr,.5f,1.25f);float sl=(p0*exp(-tt)+.62f*p1*exp(-.42f*tt)+.42f*p2*exp(-.13f*tt))*9.2f*powder;float up=cl(.5f+.5f*(p.z-par[18])/40.f,0,1);
        V3 S=(sc*sl+(sky*(.35f+.65f*up)+gr*(1-.6f*up))*(.12f+.88f*A)*cl(.70f+.75f*cr,.6f,1.2f)+F*par[19]*(.55f+.45f*powder))*alb;float ex=e*sg*st;float a=1-exp(-ex);L=L+S*(T*a);T*=1-a;}t+=st;}
    O[0]=L.x;O[1]=L.y;O[2]=L.z;O[3]=1-T;}}
// ================================================================ llamas de metano
// pl: n x 16: x y z  ax ay az  r  L  I  tipo(0 nivel del mar,1 vacio,2 mezcla lejana) fase apertura diamantes  cr cg cb(multiplicador)
extern "C" void plume_render(int n,const float*pl,const float*cam,int W,int H,float time,float zg,const float*depth,float*out,int samples,float shutter){
  Cam C(cam);
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float*O=out+3*((size_t)y*W+x);V3 d=C.ray(x+.5f,y+.5f);d=nrm(d);float zmax=depth?depth[(size_t)y*W+x]:1e9f;V3 acc;float jit=rnd((uint32_t)(y*W+x)+(uint32_t)(time*977)*131u);
    for(int q=0;q<n;q++){const float*e=pl+16*q;float I=e[8];if(I<=0)continue;V3 p(e[0],e[1],e[2]),a(e[3],e[4],e[5]);float r=e[6],L=e[7],ap=e[11],dia=e[12];int ty=(int)e[9];float Rm=r*(1+ap)*2.4f;
      V3 b=cross(fabsf(a.z)>.9f?V3(1,0,0):V3(0,0,1),a);b=nrm(b);V3 c=cross(a,b);V3 w=C.c-p;float hp=sqrtf(dot(w,w))/C.F/(r*.9f);float a1=exp(-hp*hp*9.6f*1.6f),a2=exp(-hp*hp*59.f*1.6f),a0=exp(-hp*hp*9.f);      // apaga el ruido mas fino que un pixel
      // cilindro envolvente (cono): tramo del rayo
      float da=dot(d,a),wa=dot(w,a);V3 dp=d-a*da,wp=w-a*wa;float A=dot(dp,dp),B=dot(dp,wp),Q=dot(wp,wp)-Rm*Rm;float t0,t1;if(A<1e-8f){if(Q>0)continue;t0=0;t1=1e9;}else{float D=B*B-A*Q;if(D<0)continue;D=sqrtf(D);t0=(-B-D)/A;t1=(-B+D)/A;}
      if(fabsf(da)>1e-6f){float s0=(-r*.2f-wa)/da,s1=(L-wa)/da;if(s0>s1)swap(s0,s1);t0=max(t0,s0);t1=min(t1,s1);}t0=max(t0,0.f);t1=min(t1,zmax);if(t1<=t0)continue;
      int N=samples;float dt=(t1-t0)/N;V3 em;for(int i=0;i<N;i++){float t=t0+(i+jit)*dt;V3 P=C.c+d*t;if(P.z<zg)continue;V3 v=P-p;float s=dot(v,a);if(s<0)continue;float u=s/L;float vb=dot(v,b),vc=dot(v,c);float R=r*(1+ap*(ty==1?powf(u,.55f):u));
        float sp=ty==1?90.f:150.f;float ns=1.f/(r*.9f);float k=0,k2=0;for(int m=0;m<2;m++){float tt=time+shutter*(m*.5f);float al=(s-sp*tt)*ns;k+=.5f*tx(vb*ns*3.1f+e[10]*13,vc*ns*3.1f+e[10]*5,al*.9f);k2+=.5f*tx(vb*ns*7.7f+e[10]*3,vc*ns*7.7f,al*2.4f+31);}k*=a1;k2*=a2;
        float wob=(.03f+.42f*u)*(ty==1?.35f:1.f);float ro=sqrtf(vb*vb+vc*vc)/R;float rn=ro*(1+wob*(k*.75f+k2*.40f));if(rn>2.3f)continue;
        float fin=ss(1.f,.45f,u);float core,sh,mid;V3 E;
        if(ty==1){float f=1/((1+3.2f*u)*(1+3.2f*u));core=exp(-rn*rn*5.5f)*exp(-u*5);mid=exp(-rn*rn*1.6f)*f*fin;sh=exp(-powf((rn-1.f)/.22f,2))*f*fin;core*=fin;E=V3(1.0f,.98f,1.25f)*(core*3.0f)+V3(.30f,.42f,1.0f)*(mid*.55f)+V3(.62f,.40f,1.0f)*(sh*.30f);}
        else{ // nucleo azul-blanco, capa de mezcla violeta, cola naranja muy tenue; diamantes de choque
          float cl_=1.62f*r*2;float zc=s/cl_;float fr=zc-floorf(zc);float dd=exp(-powf((fr-.5f)/.17f,2)-powf(ro/(.30f+.12f*fabsf(fr-.5f)),2))*exp(-zc*.24f)*(zc>.35f);dd*=a0;float brr=.72f+.28f*a0*cosf(6.2832f*(zc-.5f))*exp(-zc*.18f);
          core=exp(-rn*rn*4.2f)*exp(-u*3.1f)*brr;mid=exp(-rn*rn*1.7f)*exp(-u*1.7f)*fin;sh=exp(-powf((rn-.92f)/.30f,2))*fin;float hot=ss(.05f,.55f,u);V3 cm=mix(V3(.70f,.74f,1.25f),V3(1.35f,.62f,.26f),hot),cs=mix(V3(.55f,.30f,1.05f),V3(1.15f,.40f,.20f),ss(.08f,.65f,u));
          core*=ss(1.f,.55f,u);E=V3(1.12f,1.05f,1.12f)*(core*2.6f)+cm*(mid*(.55f+.35f*k)*(1-.25f*u))+cs*(sh*.26f*(1+.6f*k2))+V3(1.30f,1.05f,.95f)*(dd*dia*5.0f);if(ty==2)E=E*1.f;}
        em=em+E*max(0.f,1+.25f*k2);}
      float g=I*dt/(r*2);acc=acc+em*V3(e[13],e[14],e[15])*g;}
    O[0]+=acc.x;O[1]+=acc.y;O[2]+=acc.z;}}
// ================================================================ Tierra: foto real de NASA + atmosfera por dispersion simple
// base: imagen lineal RGB (n x n) del disco; bpar: cx cy radio_px ; ejes del disco (centro, derecha, arriba) en mundo
extern "C" void earth_render(const float*img,int n,const float*bpar,const float*axes,const float*cam,int W,int H,const float*sund,float sunI,float cloudsAmt,float detail,float time,float expo,float*out){
  Cam C(cam);/* unidades km, centro de la Tierra en (0,0,0) */const float R=6371,RA=R+90;V3 S=nrm(V3(sund[0],sund[1],sund[2]));V3 ac(axes[0],axes[1],axes[2]),ar(axes[3],axes[4],axes[5]),au(axes[6],axes[7],axes[8]);const V3 br(5.8e-3f,13.5e-3f,33.1e-3f);const float bm=4.5e-3f,Hr=8.f,Hm=1.3f;
  auto sph=[&](V3 o,V3 d,float r,float&a,float&b){float B=dot(o,d),c=dot(o,o)-r*r,D=B*B-c;if(D<0)return false;D=sqrtf(D);a=-B-D;b=-B+D;return b>0;};
  auto bil=[&](float x,float y){x=cl(x,0,n-1.01f);y=cl(y,0,n-1.01f);int i=x,j=y;float a=x-i,b=y-j;const float*p=img+3*((size_t)j*n+i);V3 q;float*z=&q.x;for(int c=0;c<3;c++)z[c]=mixf(mixf(p[c],p[c+3],a),mixf(p[3*n+c],p[3*n+c+3],a),b);return q;};
  auto od=[&](V3 p,float&r,float&m){float a,b;r=m=0;if(!sph(p,S,RA,a,b))return;float g0,g1;if(sph(p,S,R,g0,g1)&&g0>0){r=m=1e4;return;}float ds=b/8;for(int i=0;i<8;i++){V3 q=p+S*((i+.5f)*ds);float h=max(0.f,len(q)-R);r+=exp(-h/Hr)*ds;m+=exp(-h/Hm)*ds;}};
#pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float*O=out+3*((size_t)y*W+x);V3 d=nrm(C.ray(x+.5f,y+.5f));float a,b;V3 L;if(!sph(C.c,d,RA,a,b)){O[0]=O[1]=O[2]=0;continue;}float t0=max(0.f,a),t1=b,g0,g1;bool hit=sph(C.c,d,R,g0,g1)&&g0>0;if(hit)t1=g0;
    float pr,pm;float mu=dot(d,S);pr=.0597f*(1+mu*mu);{float g=.78f;float q=1+g*g-2*g*mu;pm=.1194f*((1-g*g)*(1+mu*mu))/((2+g*g)*q*sqrtf(q));}
    int N=28;float dr=0,dm=0;V3 sr,sm;for(int i=0;i<N;i++){float u0=(float)i/N,u1=(i+1.f)/N;/* muestreo concentrado cerca del punto mas bajo */float s0=t0+(t1-t0)*(hit?1-powf(1-u0,2.2f):u0),s1=t0+(t1-t0)*(hit?1-powf(1-u1,2.2f):u1);float ds=s1-s0;V3 p=C.c+d*((s0+s1)*.5f);float h=max(0.f,len(p)-R);float er=exp(-h/Hr)*ds,em=exp(-h/Hm)*ds;dr+=er*.5f;dm+=em*.5f;float lr,lm;od(p,lr,lm);V3 T(exp(-(br.x*(dr+lr)+bm*1.1f*(dm+lm))),exp(-(br.y*(dr+lr)+bm*1.1f*(dm+lm))),exp(-(br.z*(dr+lr)+bm*1.1f*(dm+lm))));sr=sr+T*er;sm=sm+T*em;dr+=er*.5f;dm+=em*.5f;}
    L=(sr*br*pr+sm*(bm*pm))*sunI;L=L+(sr*br*(.35f*sunI/(4*3.14159f)));
    if(hit){V3 p=C.c+d*t1;V3 nn=p*(1/R);float zc=dot(nn,ac),xr=dot(nn,ar),yu=dot(nn,au);V3 c;float persp=1.f/((3.f-zc)*.35355f); if(zc>.335f){c=bil(bpar[0]+xr*bpar[2]*persp,bpar[1]-yu*bpar[2]*persp);}else c=V3(.01,.03,.08);
      float lum=(c.x+c.y+c.z)/3;V3 q=nn*(R/9.f);float w=tx(q.x*.11f,q.y*.11f,q.z*.11f);float n1=tx(q.x*.5f+w*3,q.y*.5f,q.z*.5f+w*2),n2=tx(q.x*1.7f+w*5,q.y*1.7f,q.z*1.7f),n3=tx(q.x*5.1f+w*7,q.y*5.1f,q.z*5.1f),n4=tx(q.x*15.f,q.y*15.f,q.z*15.f);float fb=.42f*n1+.30f*n2+.20f*n3+.14f*n4;
      float px=t1/C.F/9.f;float fade=ss(.9f,.10f,px*3);float cl0=ss(.10f,.55f,lum+.16f*fb*detail*fade);float extra=ss(.45f,1.25f,.5f*n1+.45f*n2+.35f*n3+.2f*n4+.3f*w)*cloudsAmt*fade;V3 base=c*(1+.35f*fb*detail*fade);V3 cw(.92f,.93f,.95f);base=mix(base,cw*(.75f+.35f*lum),cl(cl0*.55f*detail*fade+extra,0,1));
      float nl=dot(nn,S);float lr,lm;od(p*1.0002f,lr,lm);V3 T(exp(-(br.x*lr+bm*lm)),exp(-(br.y*lr+bm*lm)),exp(-(br.z*lr+bm*lm)));V3 Tv(exp(-(br.x*dr+bm*1.1f*dm)),exp(-(br.y*dr+bm*1.1f*dm)),exp(-(br.z*dr+bm*1.1f*dm)));
      V3 hv=nrm(S-d);bool ocean=c.z>c.x*1.5f&&lum<.10f;float spec=ocean?powf(max(0.f,dot(nn,hv)),220.f)*3.2f*(1-cl0):0;
      V3 sf=base*T*(max(0.f,nl)*sunI/3.14159f)+T*(spec*sunI*.18f)+base*V3(.10f,.17f,.32f)*(sunI*.05f*max(0.f,nl+.1f));L=L+sf*Tv;}
    O[0]=L.x*expo;O[1]=L.y*expo;O[2]=L.z*expo;}}
// ================================================================ nubes volumetricas procedurales en una capa
// par: 0 zbase 1 ztecho 2 cobertura 3 sigma 4 escala 5 tx 6 ty 7 paso 8..10 sol dir 11..13 sol rgb 14..16 cielo 17..19 suelo 20 alcance 21 detalle
extern "C" void clouds_render(const float*cam,int W,int H,const float*q,float*out,uint32_t seed){Cam C(cam);float z0=q[0],z1=q[1];V3 S=nrm(V3(q[8],q[9],q[10])),sc(q[11],q[12],q[13]),sk(q[14],q[15],q[16]),gr(q[17],q[18],q[19]);float sg=q[3],k=q[4];
  auto den=[&](V3 p,bool hi){float h=(p.z-z0)/(z1-z0);if(h<0||h>1)return 0.f;float x=(p.x+q[5])*k,y=(p.y+q[6])*k,z=p.z*k;float a=tx(x*.45f,y*.45f,z*.45f)*.62f+tx(x*1.1f+5,y*1.1f,z*1.1f)*.36f;float sh=ss(0.f,.12f,h)*ss(1.f,.35f,h);float d=a*.55f+q[2]*1.5f-.75f-(1-sh)*.85f;if(d<-.25f)return 0.f;d+=tx(x*2.9f,y*2.9f+3,z*2.9f)*.17f;if(hi)d+=(tx(x*7.3f,y*7.3f,z*7.3f)*.085f+tx(x*17.f,y*17.f,z*17.f)*.045f)*q[21];return d>0?min(1.f,d*2.6f):0.f;};
#pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float*O=out+4*((size_t)y*W+x);O[0]=O[1]=O[2]=O[3]=0;V3 d=nrm(C.ray(x+.5f,y+.5f));float a,b;if(fabsf(d.z)<1e-5f)d.z=1e-5f;a=(z0-C.c.z)/d.z;b=(z1-C.c.z)/d.z;if(a>b)swap(a,b);a=max(a,0.f);b=min(b,q[20]);if(b<=a)continue;float cs=dot(d,S);float p0=hg(cs,.8f)*.55f+hg(cs,-.2f)*.45f,p1=hg(cs,.35f);float T=1;V3 L;float st=q[7];float t=a+st*rnd(seed*97u+(uint32_t)(y*W+x));int it=0;
    while(t<b&&T>.01f&&it++<900){V3 p=C.c+d*t;float s2=st*(1+t*.0011f);float e=den(p,true);if(e>0){float ta=0,l=(z1-z0)*.05f,s=0;for(int i=0;i<6;i++){ta+=den(p+S*(s+l*.5f),false)*l;s+=l;l*=1.6f;}ta*=sg;float h=(p.z-z0)/(z1-z0);float pw=1-.5f*exp(-e*sg*(z1-z0)*.12f);float sl=(p0*exp(-ta)+.6f*p1*exp(-.4f*ta)+.4f*.0796f*exp(-.12f*ta))*9.2f*pw;V3 c=sc*sl+sk*(.35f+.65f*h)+gr*(.5f*(1-h));float al=1-exp(-e*sg*s2);L=L+c*(T*al);T*=1-al;t+=s2;}else t+=s2*1.6f;}
    O[0]=L.x;O[1]=L.y;O[2]=L.z;O[3]=1-T;}}
// ================================================================ revelado: LUT 3D (AgX) con entrada log2, grano fotografico
extern "C" void grade(const float*in,int W,int H,const float*lut,int n,float lo,float hi,float expo,const float*grain,float gk,uint8_t*out){float sc=(n-1)/(hi-lo);
#pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){const float*p=in+3*((size_t)y*W+x);float c[3];int I[3];float f[3];for(int i=0;i<3;i++){float v=log2f(max(p[i]*expo,1e-6f));v=cl((v-lo)*sc,0,n-1.001f);I[i]=v;f[i]=v-I[i];}
    float r[3]={0,0,0};for(int m=0;m<8;m++){float w=((m&1)?f[0]:1-f[0])*((m&2)?f[1]:1-f[1])*((m&4)?f[2]:1-f[2]);const float*q=lut+3*(((size_t)(I[2]+(m>>2))*n+(I[1]+((m>>1)&1)))*n+(I[0]+(m&1)));for(int i=0;i<3;i++)r[i]+=w*q[i];}
    float l=(r[0]+r[1]+r[2])/3;const float*g=grain+3*((size_t)y*W+x);float a=gk*(.35f+1.0f*sqrtf(max(0.f,l*(1-l)))*1.6f);uint8_t*o=out+3*((size_t)y*W+x);for(int i=0;i<3;i++)o[2-i]=(uint8_t)cl((r[i]+g[i]*a)*255.f+.5f,0,255);}}
