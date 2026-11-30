/* Versioned Q2 completion engine. Planning functions never receive hidden y. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#define API __declspec(dllexport)
#define NOUT 25
#define NFEAT 14
typedef struct { double pp,pv,vv,E,at,bad; } Belief;
typedef struct { Belief b,p; int pending; double arrival; } PlanningState;
typedef struct { Belief b; double x[6],change,nis,alignment; int pending,budget; double due; } Actual;
typedef struct { int n,fulln,B,kind,lossmode,enhanced,source; const double *t,*model; double q,r,g,delay,lambda,horizon,rho,kappa,yscale,threshold,pi,rate,beta[4],calq[5]; uint64_t nodes; } Config;
typedef struct {double cost;uint64_t mask;} Answer;
static void trans(double h,Config*c,double*a,double*e,double*pp,double*pv,double*vv){
 h=fmax(0,h);*e=exp(-c->g*h);*a=(1-*e)/c->g;double b=(1-exp(-2*c->g*h))/(2*c->g);
 *pp=c->q*(h-2*(*a)+b)/(c->g*c->g);*pv=c->q*((*a)-b)/c->g;*vv=c->q*b;
}
static void prop(Belief b,double t,Config*c,double*pp,double*pv,double*vv,double*E){double a,e,u,v,w;trans(t-b.at,c,&a,&e,&u,&v,&w);*pp=b.pp+2*a*b.pv+a*a*b.vv+u;*pv=e*(b.pv+a*b.vv)+v;*vv=e*e*b.vv+w;*E=e*e*b.E;}
static Belief expected(Belief b,double t,Config*c){double pp,pv,vv,E;prop(b,t,c,&pp,&pv,&vv,&E);double S=pp+c->r;Belief p={pp-pp*pp/S,pv-pp*pv/S,vv-pv*pv/S,E+3*pv*pv/S,t,c->pi+(b.bad-c->pi)*exp(-c->rate*(t-b.at))};return p;}
static double risk(Belief b,double t,Config*c){double pp,pv,vv,E;prop(b,t,c,&pp,&pv,&vv,&E);double a=(1-exp(-c->g*(t-b.at)))/c->g,V=3*(pp+c->r);if(c->lossmode)return c->beta[0]+c->beta[1]*sqrt(fmax(V,0))+c->beta[2]*a*sqrt(fmax(b.E,0))+c->beta[3]*sqrt(fmax(V,0))*b.bad;return c->beta[0]+c->beta[1]*V+c->beta[2]*a*a*b.E+c->beta[3]*V*b.bad;}
static Answer solve(Config*c,PlanningState s,int k,int budget,int maxnew){
 c->nodes++;if(s.pending&&s.arrival<=c->t[k]+1e-10){s.b=s.p;s.pending=0;}
 double loss=risk(s.b,c->t[k],c)/c->fulln;
 if(k==c->n){Answer a={loss,0};return a;}
 Answer w=solve(c,s,k+1,budget,maxnew);w.cost+=loss;
 if(budget>0&&maxnew>0&&!s.pending){PlanningState u=s;u.pending=1;u.p=expected(s.b,c->t[k],c);u.arrival=c->t[k]+c->delay;Answer a=solve(c,u,k+1,budget-1,maxnew-1);a.cost+=loss+c->lambda;if(a.cost<w.cost-1e-12){a.mask|=1ULL<<k;return a;}}
 return w;
}
static void root_values(Actual*s,int k,Config*c,double*wait,double*req){
 Config p=*c;int ahead=(int)ceil(c->horizon*(c->fulln-k)-1e-9);p.n=k+(ahead<1?1:ahead);if(p.n>c->fulln)p.n=c->fulln;p.nodes=0;
 PlanningState w={0};w.b=s->b;int lim=c->kind==4?1:s->budget;
 Answer a=solve(&p,w,k+1,s->budget,lim);*wait=a.cost;
 w.pending=1;w.p=expected(s->b,c->t[k],c);w.arrival=c->t[k]+c->delay;
 a=solve(&p,w,k+1,s->budget-1,lim-1);*req=c->lambda+a.cost;c->nodes+=p.nodes;
}
static void features(Actual*s,int k,Config*c,double gap,double*f){
 double pp,pv,vv,E;prop(s->b,c->t[k],c,&pp,&pv,&vv,&E);double rem=c->t[c->fulln]-c->t[k];
 f[0]=log1p(3*(pp+c->r));f[1]=log1p(sqrt(fmax(s->b.E,0)));f[2]=c->t[k]-s->b.at;f[3]=(double)s->budget/(c->B?c->B:1);f[4]=rem;f[5]=c->delay;f[6]=c->B;f[7]=gap/c->yscale;f[8]=fmax(0,rem-c->delay)/fmax(rem,1e-9);
 f[9]=log1p(fmax(0,s->change));f[10]=log1p(fmax(0,s->nis));f[11]=s->alignment;f[12]=c->source==1;f[13]=c->source==2;
}
static void correction(const double*pack,const double*f,double*mean,double*spread,int*ood){
 *mean=0;*spread=0;*ood=0;if(!pack||(int)pack[0]==0)return;
 int family=pack[0],nf=pack[1],p=pack[2],nm=pack[3];const double*cent=pack+7,*sc=cent+nf,*lo=sc+nf,*hi=lo+nf,*kn=hi+nf,*coef=kn+3*nf;
 double x[80]={0};x[0]=1;for(int j=0;j<nf;j++){double span=fmax(hi[j]-lo[j],1e-6);if(f[j]<lo[j]-.1*span||f[j]>hi[j]+.1*span)*ood=1;x[1+j]=(f[j]-cent[j])/sc[j];if(family==2)for(int z=0;z<3;z++)x[1+nf+3*j+z]=fmax(0,x[1+j]-kn[3*j+z]);}
 double predictions[20]={0};
 for(int m=0;m<nm;m++){
  if(family<3){const double*b=coef+m*p;for(int j=0;j<p;j++)predictions[m]+=x[j]*b[j];}
  else {const double*tree=coef+m*75;int node=0;for(int depth=0;depth<6;depth++){const double*v=tree+5*node;if(v[0]<0){predictions[m]=v[4];break;}int feature=v[0];node=x[1+feature]<=v[1]?(int)v[2]:(int)v[3];}}
 }
 *mean=predictions[0];if(nm>2){double mu=0;for(int j=1;j<nm;j++)mu+=predictions[j]/(nm-1);double v=0;for(int j=1;j<nm;j++)v+=(predictions[j]-mu)*(predictions[j]-mu)/(nm-1);*spread=sqrt(v);}
}
static int legal(Actual*s,int k,Config*c){return k>0&&k<c->fulln&&s->pending<0&&s->budget>0;}
static int decide(Actual*s,int k,Config*c,uint64_t mask,double*o){
 if(!legal(s,k,c))return 0;
 if(c->kind==0)return 0;
 if(c->kind==1)return (mask>>k)&1;
 double pp,pv,vv,E;prop(s->b,c->t[k],c,&pp,&pv,&vv,&E);
 if(c->kind==2)return sqrt(7.814727903*(pp+c->r))>=c->threshold;
 if(c->kind==3){double age=fmax(.1,fmin(2,c->t[k]-s->b.at)),kn[5]={.1,.2,.5,1,2},q=c->calq[4];for(int j=0;j<4;j++)if(age<=kn[j+1]){double f=log(age/kn[j])/log(kn[j+1]/kn[j]);q=exp(log(c->calq[j])*(1-f)+log(c->calq[j+1])*f);break;}return sqrt(2*q*(pp+c->r))>=c->threshold;}
 double qw,qr;root_values(s,k,c,&qw,&qr);double delta=qw-qr;int base=delta>1e-12;double f[NFEAT],pred=0,sigma=0;int ood=0;features(s,k,c,delta,f);
 if(c->kind>=6&&c->rho>0)correction(c->model,f,&pred,&sigma,&ood);
 double corrected=delta+c->rho*c->yscale*pred,unc=c->rho*c->yscale*sigma;int action=base;
 if(!ood&&c->kind>=6){int proposed=corrected>1e-12;if(proposed==base)action=base;else if(fabs(corrected)>c->kappa*unc+1e-12)action=proposed;}
 if(o){o[11]=delta;o[15]=qw;o[16]=qr;o[18]=corrected;o[19]=unc;o[20]=ood;o[21]=base;o[22]=pred*c->yscale;}
 return action;
}
static void arrival(Actual*s,int k,Config*c,const double*y,const int*bad,double*o){
 if(s->pending<0||s->due>c->t[k]+1e-10)return;
 int j=s->pending;double pp,pv,vv,E,a,e,u,v,w;prop(s->b,c->t[j],c,&pp,&pv,&vv,&E);trans(c->t[j]-s->b.at,c,&a,&e,&u,&v,&w);double S=pp+c->r,change=0,nis=0,dot=0,n0=0,n1=0;
 for(int z=0;z<3;z++){double pm=s->x[z]+a*s->x[z+3],vm=e*s->x[z+3],err=y[3*j+z]-pm,newv=vm+pv/S*err;s->x[z]=pm+pp/S*err;s->x[z+3]=newv;change+=(newv-vm)*(newv-vm);nis+=err*err/S;dot+=newv*vm;n0+=vm*vm;n1+=newv*newv;}
 double dt=c->t[j]-s->b.at;s->change=sqrt(change)/fmax(dt,.05);s->nis=nis;s->alignment=n0*n1>1e-12?dot/sqrt(n0*n1):0;
 s->b=(Belief){pp-pp*pp/S,pv-pp*pv/S,vv-pv*pv/S,n1,c->t[j],bad[j]};
 if(o){o[8]=1;o[12]=j;o[13]=s->due;}s->pending=-1;
}
static void predict(Actual*s,int k,Config*c,double*o){double pp,pv,vv,E,a,e,u,v,w;prop(s->b,c->t[k],c,&pp,&pv,&vv,&E);trans(c->t[k]-s->b.at,c,&a,&e,&u,&v,&w);for(int j=0;j<3;j++)o[j]=s->x[j]+a*s->x[j+3];o[3]=pp+c->r;o[4]=c->t[k]-s->b.at;o[5]=s->b.E;o[6]=s->b.bad;o[23]=s->change;o[24]=s->nis;}
static void request(Actual*s,int k,Config*c){s->pending=k;s->due=c->t[k]+c->delay;s->budget--;}
static void setup(Config*c,int n,const double*t,const double*a,const int*i,const double*model){memset(c,0,sizeof(*c));c->n=c->fulln=n;c->t=t;c->q=a[0];c->r=a[1];c->g=4;c->delay=a[2];c->lambda=a[3];c->horizon=a[4];c->rho=a[5];c->kappa=a[6];c->yscale=a[7];c->threshold=a[8];c->pi=a[9];c->rate=a[10];for(int j=0;j<4;j++)c->beta[j]=a[11+j];for(int j=0;j<5;j++)c->calq[j]=a[15+j];c->B=i[0];c->kind=i[1];c->lossmode=i[2];c->enhanced=i[3];c->source=i[4];c->model=model;}
static Actual initialize(const double*x,const double*P,const int*bad,const double*init,int B){Actual s={0};for(int j=0;j<6;j++)s.x[j]=x[j];s.b=(Belief){P[0],P[1],P[2],x[3]*x[3]+x[4]*x[4]+x[5]*x[5],0,bad[0]};s.pending=-1;s.budget=B;s.change=init[0];s.nis=init[1];s.alignment=init[2];return s;}
static void simulate(Config*c,const double*y,const int*bad,Actual s,uint64_t mask,double*out,Actual*states){
 for(int k=0;k<=c->fulln;k++){double*o=out+NOUT*k;memset(o,0,sizeof(double)*NOUT);o[12]=-1;arrival(&s,k,c,y,bad,o);predict(&s,k,c,o);if(states)states[k]=s;o[17]=legal(&s,k,c);uint64_t before=c->nodes;int action=decide(&s,k,c,mask,o);if(action){request(&s,k,c);o[7]=1;}o[9]=s.budget;o[10]=s.pending>=0;o[14]=(double)(c->nodes-before);}
}
static void tail(Config*c,const double*y,const int*bad,const int*good,Actual s,int k,int forced,double*cost){
 int count=0;for(int j=1;j<=c->fulln;j++)count+=good[j];cost[0]=cost[1]=0;if(forced)request(&s,k,c);
 for(int j=k+1;j<=c->fulln;j++){double o[NOUT]={0};arrival(&s,j,c,y,bad,o);predict(&s,j,c,o);if(good[j]){double e=0;for(int z=0;z<3;z++){double d=o[z]-y[3*j+z];e+=d*d;}cost[0]+=e/count;cost[1]+=sqrt(e)/count;}if(decide(&s,j,c,0,0))request(&s,j,c);}
}
API void replay_v2(int n,const double*t,const double*y,const int*bad,const double*x,const double*P,const double*init,const double*a,const int*i,const double*model,uint64_t mask,double*out){Config c;setup(&c,n,t,a,i,model);Actual s=initialize(x,P,bad,init,c.B);simulate(&c,y,bad,s,mask,out,0);}
API void correction_predict(const double*model,const double*features_in,double*out){int ood=0;correction(model,features_in,out,out+1,&ood);out[2]=ood;}
/* State-only decision API: no reference positions, future quality or cohort. */
API void action_v2(int n,const double*t,int k,const double*state,const double*a,const int*i,const double*model,double*out){
 Config c;setup(&c,n,t,a,i,model);Actual s={0};for(int j=0;j<6;j++)s.x[j]=state[j];s.b=(Belief){state[6],state[7],state[8],state[3]*state[3]+state[4]*state[4]+state[5]*state[5],state[9],state[10]};s.change=state[11];s.nis=state[12];s.alignment=state[13];s.budget=(int)state[14];s.pending=(int)state[15];memset(out,0,sizeof(double)*NOUT);predict(&s,k,&c,out);out[17]=legal(&s,k,&c);out[7]=decide(&s,k,&c,0,out);out[9]=s.budget-(int)out[7];out[10]=s.pending>=0||out[7]>0;
}
/* Each label row: 14 causal features, DP gap, paired MSE gap, paired MDE gap,
 wait MSE, request MSE, decision index. Hidden future only read by tail scoring. */
API int pair_labels(int n,const double*t,const double*y,const int*bad,const int*good,const double*x,const double*P,const double*init,const double*a,const int*i,const double*continuation,uint64_t mask,uint64_t selected,double*out){
 Config c;setup(&c,n,t,a,i,continuation);Actual states[64];double replay[64*NOUT];Actual s=initialize(x,P,bad,init,c.B);simulate(&c,y,bad,s,mask,replay,states);Config cont=c;cont.kind=continuation&&(int)continuation[0]>0?6:5;
 int rows=0;for(int k=1;k<n;k++){if(!((selected>>k)&1)||!legal(states+k,k,&c))continue;Actual st=states[k];Config base=cont;base.kind=5;base.rho=0;double qw,qr;root_values(&st,k,&base,&qw,&qr);double*outrow=out+20*rows;features(&st,k,&base,qw-qr,outrow);double cw[2],cr[2];tail(&cont,y,bad,good,st,k,0,cw);tail(&cont,y,bad,good,st,k,1,cr);outrow[14]=qw-qr;outrow[15]=cw[0]-cr[0];outrow[16]=cw[1]-cr[1];outrow[17]=cw[0];outrow[18]=cr[0];outrow[19]=k;rows++;}return rows;
}
