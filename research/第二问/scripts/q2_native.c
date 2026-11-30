/* Q2 causal replay, separate from frozen Q1. AI-assisted, 2026-11-21. */
#include <math.h>
#include <stdint.h>
#define API __declspec(dllexport)
typedef struct { double pp,pv,vv,E,at,bad; } Belief;
typedef struct { Belief b,p; int pending; double arrival; } State;
typedef struct { int n,B,kind; const double *t; double q,r,g,delay,lambda,beta[4],pi,rate; uint64_t nodes; } Plan;
typedef struct { double cost; uint64_t mask; } Answer;
static void trans(double h,double g,double q,double *a,double *e,double *pp,double *pv,double *vv){
 *e=exp(-g*h); *a=(1-*e)/g; double b=(1-exp(-2*g*h))/(2*g);
 *pp=q*(h-2*(*a)+b)/(g*g); *pv=q*((*a)-b)/g; *vv=q*b;
}
static void propagate(Belief b,double now,Plan *c,double *pp,double *pv,double *vv,double *E){
 double a,e,u,v,w;trans(fmax(0,now-b.at),c->g,c->q,&a,&e,&u,&v,&w);
 *pp=b.pp+2*a*b.pv+a*a*b.vv+u; *pv=e*(b.pv+a*b.vv)+v;*vv=e*e*b.vv+w;*E=e*e*b.E;
}
static Belief expected_update(Belief b,double now,Plan *c){
 double pp,pv,vv,E;propagate(b,now,c,&pp,&pv,&vv,&E); double S=pp+c->r;
 Belief p={pp-pp*pp/S,pv-pp*pv/S,vv-pv*pv/S,E+3*pv*pv/S,now,
 c->pi+(b.bad-c->pi)*exp(-c->rate*(now-b.at))}; return p;
}
static double risk(Belief b,double now,Plan *c){
 double pp,pv,vv,E;propagate(b,now,c,&pp,&pv,&vv,&E);
 double a=(1-exp(-c->g*(now-b.at)))/c->g,V=pp+c->r;
 return c->beta[0]+c->beta[1]*3*V+c->beta[2]*a*a*b.E+c->beta[3]*3*V*b.bad;
}
static Answer solve(Plan *c,State s,int k,int budget,int maxnew){
 c->nodes++;
 if(s.pending && s.arrival<=c->t[k]+1e-10){s.b=s.p;s.pending=0;}
 double loss=k?risk(s.b,c->t[k],c)*(c->t[k]-c->t[k-1])/(c->t[c->n]-c->t[0]):0;
 if(k==c->n){Answer a={loss,0};return a;}
 Answer w=solve(c,s,k+1,budget,maxnew);w.cost+=loss;
 if(k>0 && budget>0 && maxnew>0 && !s.pending){
   State u=s;u.pending=1;u.p=expected_update(s.b,c->t[k],c);u.arrival=c->t[k]+c->delay;
   Answer a=solve(c,u,k+1,budget-1,maxnew-1);a.cost+=loss+c->lambda;
   if(a.cost<w.cost-1e-12){a.mask|=(1ULL<<k);return a;}
 }
 return w;
}
/* out columns: prediction xyz,V,age,last-speed2,lastbad,request,arrival,
 remaining budget,pending,VOI,capture index used,arrival time,nodes */
API void replay(int n,const double *t,const double *z,const int *bad,const double *x0,
 const double *P0,double q,double r,double gamma,int B,double delay,int kind,
 double threshold,double lambda,const double *beta,const double *calq,
 double pi,double rate,uint64_t fixedmask,double *out){
 Plan c={0};c.n=n;c.B=B;c.t=t;c.q=q;c.r=r;c.g=gamma;c.delay=delay;c.lambda=lambda;c.pi=pi;c.rate=rate;
 for(int j=0;j<4;j++)c.beta[j]=beta[j];
 Belief b={P0[0],P0[1],P0[2],x0[3]*x0[3]+x0[4]*x0[4]+x0[5]*x0[5],t[0],bad[0]};
 double x[6];for(int j=0;j<6;j++)x[j]=x0[j];
 int pending=-1,remaining=B;double due=0;uint64_t mask=0;
 for(int k=0;k<=n;k++){
   double *o=out+15*k;for(int j=0;j<15;j++)o[j]=0;o[12]=-1;
   int arrived=0;
   if(pending>=0 && due<=t[k]+1e-10){
     double pp,pv,vv,E,a,e,u,v,w;propagate(b,t[pending],&c,&pp,&pv,&vv,&E);
     trans(t[pending]-b.at,gamma,q,&a,&e,&u,&v,&w);double S=pp+r;
     for(int j=0;j<3;j++){double pm=x[j]+a*x[j+3],vm=e*x[j+3],err=z[3*pending+j]-pm;x[j]=pm+pp/S*err;x[j+3]=vm+pv/S*err;}
     b=(Belief){pp-pp*pp/S,pv-pp*pv/S,vv-pv*pv/S,0,t[pending],bad[pending]};
     b.E=x[3]*x[3]+x[4]*x[4]+x[5]*x[5];o[12]=pending;o[13]=due;pending=-1;arrived=1;
   }
   double pp,pv,vv,E,a,e,u,v,w;propagate(b,t[k],&c,&pp,&pv,&vv,&E);
   trans(t[k]-b.at,gamma,q,&a,&e,&u,&v,&w);
   for(int j=0;j<3;j++)o[j]=x[j]+a*x[j+3];
   o[3]=pp+r;o[4]=t[k]-b.at;o[5]=b.E;o[6]=b.bad;o[8]=arrived;
   int request=0;
   if(kind>=4 && (k==0 || arrived)){
     State s={0};s.b=b;c.nodes=0;
     Answer ans=solve(&c,s,k,remaining,kind==4?1:remaining);mask=ans.mask;
     o[14]=(double)c.nodes;
   }
   if(k>0 && k<n && pending<0 && remaining>0){
     if(kind==1)request=(fixedmask>>k)&1;
     else if(kind==2)request=sqrt(7.814727903*o[3])>=threshold;
     else if(kind==3){double age=fmax(.1,fmin(2,o[4])),kn[5]={.1,.2,.5,1,2},cq=calq[4];
       for(int j=0;j<4;j++)if(age<=kn[j+1]){double f=log(age/kn[j])/log(kn[j+1]/kn[j]);cq=exp(log(calq[j])*(1-f)+log(calq[j+1])*f);break;}
       request=sqrt(2*cq*o[3])>=threshold;
     }else if(kind>=4)request=(mask>>k)&1;
   }
   if(request){pending=k;due=t[k]+delay;remaining--;o[7]=1;}
   o[9]=remaining;o[10]=pending>=0;
 }
}
