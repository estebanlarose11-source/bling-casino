// Calcul de la lumière de la banque : éclairage direct (ombres douces) puis rebonds par lancer de rayons, texel par texel.
// g++ -O3 -march=native -fopenmp -o lumiere lumiere.cpp ; ./lumiere scene.bin sortie rayons
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <chrono>
#include <omp.h>
#include <cstdint>
using namespace std; typedef float F;
struct V{F x,y,z;}; static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};} static inline V operator*(V a,F k){return{a.x*k,a.y*k,a.z*k};} static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static inline V nor(V a){F l=sqrtf(dot(a,a));return l>0?a*(1/l):V{0,1,0};}
struct Tri{V p,e1,e2,n[3],ng;F u[3][2];int g,m;}; struct Mat{V a;int deux;}; struct Rect{V c;F w,d;V p;}; struct Pt{V c;V p;F r;};
struct Nd{F lo[3],hi[3];int a,n;}; // feuille : n>0, a = premier ; sinon a = enfant gauche (droite = a+1)
vector<Tri> T; vector<int> ix; vector<Nd> N; vector<Mat> M; vector<Rect> LR; vector<Pt> LP; int SZ[2];
static void boite(int i,F*lo,F*hi){V p[3]={T[i].p,T[i].p+T[i].e1,T[i].p+T[i].e2};for(int k=0;k<3;k++){F*q=&p[k].x;for(int a=0;a<3;a++){lo[a]=min(lo[a],q[a]);hi[a]=max(hi[a],q[a]);}}}
static void bati(int id,int a,int n){Nd&d=N[id];F lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9},cl[3]={1e9,1e9,1e9},ch[3]={-1e9,-1e9,-1e9};vector<V> C(n);for(int i=0;i<n;i++){boite(ix[a+i],lo,hi);Tri&t=T[ix[a+i]];V c=t.p+(t.e1+t.e2)*(1/3.f);F*q=&c.x;for(int k=0;k<3;k++){cl[k]=min(cl[k],q[k]);ch[k]=max(ch[k],q[k]);}}
  for(int k=0;k<3;k++){d.lo[k]=lo[k];d.hi[k]=hi[k];} d.a=a;d.n=n; if(n<=3)return;
  const int B=16;F best=1e30;int bx=-1,bs=0;for(int k=0;k<3;k++){F w=ch[k]-cl[k];if(w<1e-6)continue;int cn[B]={0};F bl[B][3],bh[B][3];for(int b=0;b<B;b++)for(int q=0;q<3;q++){bl[b][q]=1e9;bh[b][q]=-1e9;}
    for(int i=0;i<n;i++){Tri&t=T[ix[a+i]];V c=t.p+(t.e1+t.e2)*(1/3.f);int b=min(B-1,(int)(((&c.x)[k]-cl[k])/w*B));cn[b]++;boite(ix[a+i],bl[b],bh[b]);}
    auto ar=[&](int f,int t,int&c){F l[3]={1e9,1e9,1e9},h[3]={-1e9,-1e9,-1e9};c=0;for(int b=f;b<t;b++){c+=cn[b];for(int q=0;q<3;q++){l[q]=min(l[q],bl[b][q]);h[q]=max(h[q],bh[b][q]);}}if(!c)return 0.f;F x=h[0]-l[0],y=h[1]-l[1],z=h[2]-l[2];return x*y+y*z+z*x;};
    for(int s=1;s<B;s++){int c1,c2;F q=ar(0,s,c1),r=ar(s,B,c2);if(!c1||!c2)continue;F c=q*c1+r*c2;if(c<best){best=c;bx=k;bs=s;}}}
  if(bx<0)return; F w=ch[bx]-cl[bx];int m=partition(ix.begin()+a,ix.begin()+a+n,[&](int i){Tri&t=T[i];V c=t.p+(t.e1+t.e2)*(1/3.f);return min(B-1,(int)(((&c.x)[bx]-cl[bx])/w*B))<bs;})-ix.begin()-a; if(!m||m==n)return;
  int L=N.size();N.push_back({});N.push_back({});N[id].a=L;N[id].n=0;bati(L,a,m);bati(L+1,a+m,n-m);}
static inline bool slab(const Nd&d,V o,V i,F t,F&tn){F a=(d.lo[0]-o.x)*i.x,b=(d.hi[0]-o.x)*i.x,c=(d.lo[1]-o.y)*i.y,e=(d.hi[1]-o.y)*i.y,f=(d.lo[2]-o.z)*i.z,g=(d.hi[2]-o.z)*i.z;F n=max(max(min(a,b),min(c,e)),min(f,g)),x=min(min(max(a,b),max(c,e)),max(f,g));tn=n;return x>=max(n,0.f)&&n<t;}
static inline F inv(F x){return fabsf(x)>1e-9f?1/x:(x<0?-1e9f:1e9f);}
// rayon : renvoie le triangle touché (ou -1) ; ombre = premier obstacle venu
static int ray(V o,V d,F&t,F&bu,F&bv,bool ombre){V i{inv(d.x),inv(d.y),inv(d.z)};int st[64],sp=0;st[sp++]=0;int h=-1;F q;while(sp){int id=st[--sp];const Nd&n=N[id];if(!slab(n,o,i,t,q))continue;
  if(n.n){for(int k=0;k<n.n;k++){const Tri&r=T[ix[n.a+k]];V p=cross(d,r.e2);F e=dot(r.e1,p);if(fabsf(e)<1e-12f)continue;F f=1/e;V s=o-r.p;F u=dot(s,p)*f;if(u<0||u>1)continue;V w=cross(s,r.e1);F v=dot(d,w)*f;if(v<0||u+v>1)continue;F x=dot(r.e2,w)*f;if(x>1e-4f&&x<t){t=x;h=ix[n.a+k];bu=u;bv=v;if(ombre)return h;}}}
  else{F a,b;bool A=slab(N[n.a],o,i,t,a),B=slab(N[n.a+1],o,i,t,b);if(A&&B){if(a<b){st[sp++]=n.a+1;st[sp++]=n.a;}else{st[sp++]=n.a;st[sp++]=n.a+1;}}else if(A)st[sp++]=n.a;else if(B)st[sp++]=n.a+1;}}
  return h;}
struct Tx{V p,n;int t;}; vector<Tx> X[2]; vector<int> ou[2]; vector<V> D[2],S[2],I[2],R[2],W[2]; // W : direction dominante x luminance
static inline F lu(V c){return c.x*.3f+c.y*.6f+c.z*.1f;}
const V SOL=nor({-.42f,.46f,.80f}),CS{9*1.f/(F)M_PI,9*.70f/(F)M_PI,9*.42f/(F)M_PI};
static V ciel(V d){if(d.y<-.02f)return{.10f,.09f,.09f};F h=max(0.f,d.y),k=powf(max(0.f,dot(d,SOL)),3);V c=V{.95f,.62f,.42f}*(powf(1-h,4)*(.35f+.9f*k))+V{.32f,.44f,.74f}*(.55f+.5f*h);return c;}
static inline uint32_t hs(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;return x^(x>>16);} static inline F fr(uint32_t x){return (x>>8)*(1.f/16777216);}
static void base(V n,V&a,V&b){a=nor(fabsf(n.y)<.9f?cross(n,V{0,1,0}):cross(n,V{1,0,0}));b=cross(n,a);}
static bool vis(V o,V c){V d=c-o;F l=sqrtf(dot(d,d)),t=l-.012f,u,v;return l<.02f||ray(o,d*(1/l),t,u,v,true)<0;}
static void remplit(vector<V>&L,int g,int k){int s=SZ[g];vector<char> ok(s*(size_t)s,0);
#pragma omp parallel for
  for(long i=0;i<(long)s*s;i++)ok[i]=ou[g][i]>=0; for(int q=0;q<k;q++){vector<char> o2=ok;
#pragma omp parallel for schedule(static)
    for(int y=0;y<s;y++)for(int x=0;x<s;x++){size_t i=y*(size_t)s+x;if(ok[i])continue;V a{0,0,0};int n=0;for(int j=-1;j<2;j++)for(int z=-1;z<2;z++){int X=x+z,Y=y+j;if(X<0||Y<0||X>=s||Y>=s)continue;size_t w=Y*(size_t)s+X;if(ok[w]){a=a+L[w];n++;}}if(n){L[i]=a*(1.f/n);o2[i]=1;}} ok=o2;}}
int main(int c,char**v){auto t0=chrono::steady_clock::now();auto sec=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};FILE*f=fopen(v[1],"rb");int h[6];if(!f||fread(h,4,6,f)!=6)return 1;int nt=h[0],nm=h[1],nr=h[2],np=h[3];SZ[0]=h[4];SZ[1]=h[5];int RAY=atoi(v[3]);
  auto lf=[&](int n){vector<F> a(n);if(n&&fread(a.data(),4,n,f)!=(size_t)n)exit(2);return a;};
  auto m=lf(nm*4);for(int i=0;i<nm;i++)M.push_back({{m[i*4],m[i*4+1],m[i*4+2]},(int)m[i*4+3]}); auto r=lf(nr*8);for(int i=0;i<nr;i++){F*q=&r[i*8];LR.push_back({{q[0],q[1],q[2]},q[3],q[4],{q[5],q[6],q[7]}});} auto p=lf(np*7);for(int i=0;i<np;i++){F*q=&p[i*7];LP.push_back({{q[0],q[1],q[2]},{q[3],q[4],q[5]},q[6]});}
  {auto q=lf(nt*26);T.resize(nt);for(int i=0;i<nt;i++){F*z=&q[i*(size_t)26];Tri&t=T[i];V a{z[0],z[1],z[2]},b{z[3],z[4],z[5]},d{z[6],z[7],z[8]};t.p=a;t.e1=b-a;t.e2=d-a;t.ng=nor(cross(t.e1,t.e2));for(int k=0;k<3;k++){t.n[k]={z[9+k*3],z[10+k*3],z[11+k*3]};t.u[k][0]=z[18+k*2];t.u[k][1]=z[19+k*2];}t.g=(int)z[24];t.m=(int)z[25];}} fclose(f);
  ix.resize(nt);for(int i=0;i<nt;i++)ix[i]=i;N.reserve(nt*2+2);N.push_back({});bati(0,0,nt);fprintf(stderr,"arbre %zu noeuds %.1f s\n",N.size(),sec());
  for(int g=0;g<2;g++){int s=SZ[g];ou[g].assign(s*(size_t)s,-1);for(int i=0;i<nt;i++){Tri&t=T[i];if(t.g!=g)continue;F a=t.u[0][0]*s,b=t.u[0][1]*s,x1=t.u[1][0]*s-a,y1=t.u[1][1]*s-b,x2=t.u[2][0]*s-a,y2=t.u[2][1]*s-b,e=x1*y2-x2*y1;if(fabsf(e)<1e-9f)continue;int xa=max(0,(int)floorf(a+min(0.f,min(x1,x2))-.5f)),xb=min(s-1,(int)ceilf(a+max(0.f,max(x1,x2)))),ya=max(0,(int)floorf(b+min(0.f,min(y1,y2))-.5f)),yb=min(s-1,(int)ceilf(b+max(0.f,max(y1,y2))));
      for(int y=ya;y<=yb;y++)for(int x=xa;x<=xb;x++){F px=x+.5f-a,py=y+.5f-b,u=(px*y2-x2*py)/e,w=(x1*py-px*y1)/e;if(u<-.002f||w<-.002f||u+w>1.002f)continue;size_t k=y*(size_t)s+x;if(ou[g][k]>=0)continue;V n=nor(t.n[0]*(1-u-w)+t.n[1]*u+t.n[2]*w);ou[g][k]=X[g].size();X[g].push_back({t.p+t.e1*u+t.e2*w+t.ng*.004f,n,i});}}
    fprintf(stderr,"groupe %d : %zu texels sur %d, %.1f s\n",g,X[g].size(),s*s,sec());D[g].assign(s*(size_t)s,{0,0,0});S[g]=I[g]=R[g]=W[g]=D[g];}
  long mur=0; for(int g=0;g<2;g++){int s=SZ[g];vector<int> inv_(X[g].size(),-1);
#pragma omp parallel for schedule(static)
    for(long i=0;i<(long)s*s;i++)if(ou[g][i]>=0)inv_[ou[g][i]]=i;
    // texels cachés (sous un meuble, dans un mur) : écartés puis remplis par leurs voisins
#pragma omp parallel for schedule(dynamic,512) reduction(+:mur)
    for(size_t q=0;q<X[g].size();q++){Tx&x=X[g][q];int k=inv_[q];V a,b;V ng=T[x.t].ng;base(ng,a,b);int bad=0;for(int j=0;j<12;j++){F u=(j+.5f)/12,ph=j*2.39996f,rr=sqrtf(u);V d=a*(rr*cosf(ph))+b*(rr*sinf(ph))+ng*sqrtf(1-u);F t=3,bu,bv;int w=ray(x.p,d,t,bu,bv,false);if(w>=0&&dot(T[w].ng,d)>0&&!M[T[w].m].deux)bad++;}
      if(bad>=5&&!M[T[x.t].m].deux){ou[g][k]=-1;mur++;continue;}
      V e{0,0,0},wd{0,0,0};uint32_t sd=hs(k*2654435761u+g);for(auto&l:LR){V d=l.c-x.p;F l2=dot(d,d);F mx=max(max(l.p.x,l.p.y),l.p.z)/(F)(M_PI*M_PI);F R2=(l.w*l.w+l.d*l.d)*.25f;if(mx/max(.2f,l2-R2)<.0012f||d.y<=-.02f)continue;int nx=l2<60?4:2;F som=0;for(int j=0;j<nx*nx;j++){sd=hs(sd+j);V c=l.c+V{((j%nx+fr(sd))/nx-.5f)*l.w,0,((j/nx+fr(hs(sd)))/nx-.5f)*l.d};V z=c-x.p;F r2=dot(z,z),r1=sqrtf(r2),ca=dot(z,x.n)/r1,cb=z.y/r1;if(ca<=0||cb<=0||!vis(x.p,c))continue;F co=ca*cb/max(r2,.01f);som+=co;wd=wd+z*(co/r1*lu(l.p)/(nx*nx)/(F)(M_PI*M_PI));}e=e+l.p*(som/(nx*nx)/(F)(M_PI*M_PI));}
      for(auto&l:LP){V d=l.c-x.p;F l2=dot(d,d);F mx=max(max(l.p.x,l.p.y),l.p.z)/(F)(4*M_PI*M_PI);if(mx/l2<.0012f)continue;F som=0;int nn=mx/l2>.02f?6:3;for(int j=0;j<nn;j++){sd=hs(sd+j);F z=fr(sd)*2-1,ph=fr(hs(sd))*6.2832f,rr=sqrtf(1-z*z);V c=l.c+V{rr*cosf(ph),z,rr*sinf(ph)}*l.r;V w=c-x.p;F r2=dot(w,w),ca=dot(w,x.n)/sqrtf(r2);if(ca<=0||!vis(x.p,c))continue;F co=ca/max(r2,.01f);som+=co;wd=wd+w*(co/sqrtf(r2)*lu(l.p)/nn/(F)(4*M_PI*M_PI));}e=e+l.p*(som/nn/(F)(4*M_PI*M_PI));}
      D[g][k]=e;W[g][k]=wd;F cs=dot(x.n,SOL);if(cs>0){int n=0;for(int j=0;j<4;j++){sd=hs(sd+j);V d=nor(SOL+V{fr(sd)-.5f,fr(hs(sd))-.5f,fr(hs(sd+9))-.5f}*.02f);F t=300,u,w;if(ray(x.p,d,t,u,w,true)<0)n++;}S[g][k]=CS*(cs*n/4);}}
    fprintf(stderr,"direct %d %.1f s\n",g,sec());}
  fprintf(stderr,"%ld texels cachés\n",mur);
  int IT=4;for(int it=0;it<=IT;it++){int nr=it==IT?RAY:16; for(int g=0;g<2;g++){int s=SZ[g];
#pragma omp parallel for schedule(static)
      for(long i=0;i<(long)s*s;i++)if(ou[g][i]>=0)R[g][i]=M[T[X[g][ou[g][i]].t].m].a*(D[g][i]+S[g][i]+I[g][i]);remplit(R[g],g,2);}
    for(int g=0;g<2;g++){int s=SZ[g];
#pragma omp parallel for schedule(dynamic,2048)
      for(long k=0;k<(long)s*s;k++){int q=ou[g][k];if(q<0)continue; if(it<IT&&((k/s+k%s)&1))continue; Tx&x=X[g][q];V a,b;base(x.n,a,b);uint32_t sd=hs(k*747796405u+it*77+g);V wd{0,0,0};V e_{0,0,0};auto aj=[&](V c,V d){e_=e_+c;if(it==IT)wd=wd+d*lu(c);};F r1=fr(sd),r2=fr(hs(sd));V ng=T[x.t].ng;int n=0;for(int j=0;j<nr;j++){F u=(j+r1)/nr,ph=6.2831853f*fmodf(j*.61803399f+r2,1.f),rr=sqrtf(u);V d=a*(rr*cosf(ph))+b*(rr*sinf(ph))+x.n*sqrtf(max(0.f,1-u));if(dot(d,ng)<=0)continue;n++;F t=300,bu=0,bv=0;int w=ray(x.p,d,t,bu,bv,false);if(w<0){aj(ciel(d),d);continue;}Tri&z=T[w];if(z.g<0)continue;if(dot(z.ng,d)>0&&!M[z.m].deux)continue;int S_=SZ[z.g],X_=min(S_-1,max(0,(int)((z.u[0][0]*(1-bu-bv)+z.u[1][0]*bu+z.u[2][0]*bv)*S_))),Y_=min(S_-1,max(0,(int)((z.u[0][1]*(1-bu-bv)+z.u[1][1]*bu+z.u[2][1]*bv)*S_)));aj(R[z.g][Y_*(size_t)S_+X_],d);}if(n){I[g][k]=e_*(1.f/n);if(it==IT)W[g][k]=W[g][k]+wd*(1.f/n);}}
      if(it<IT){
#pragma omp parallel for schedule(static)
        for(long k=0;k<(long)s*s;k++){if(ou[g][k]<0||!((k/s+k%s)&1))continue;V a{0,0,0};int n=0;for(long z:{k-1,k+1,k-s,k+s})if(z>=0&&z<(long)s*s&&ou[g][z]>=0){a=a+I[g][z];n++;}if(n)I[g][k]=a*(1.f/n);}}}
    fprintf(stderr,"rebond %d %.1f s\n",it+1,sec());}
  for(int g=0;g<2;g++){remplit(D[g],g,5);remplit(I[g],g,5);remplit(W[g],g,5);char n[300];snprintf(n,300,"%s%d.bin",v[2],g);f=fopen(n,"wb");fwrite(D[g].data(),12,D[g].size(),f);fwrite(I[g].data(),12,I[g].size(),f);fwrite(W[g].data(),12,W[g].size(),f);fclose(f);}
  fprintf(stderr,"fini %.1f s\n",sec());}
