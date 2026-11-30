/* Scenario rollouts: duration is read only when an execution is committed. */
#include <math.h>
#include <stdint.h>
#include <string.h>
#define API __declspec(dllexport)
#define MAXN 16
static double normal(double z){return .5*erfc(-z/1.4142135623730951);}
static double distance(int a,int b,const double*z){return hypot(z[2*a]-z[2*b],z[2*a+1]-z[2*b+1]);}
static double logsf(double z){if(z<8)return log(.5*erfc(z/1.4142135623730951));double u=1/(z*z);return -.5*z*z-log(z)-.9189385332046727+log(1-u+3*u*u-15*u*u*u+105*u*u*u*u);}
static double probability(double x,double mu,double sd){if(x<=1.2)return 0.;return fmax(0.,fmin(1.,-expm1(logsf((log(x)-mu)/sd)-logsf((log(1.2)-mu)/sd))));}
typedef struct {double t,cost,C[MAXN];int zone,reviews,done,attempt,level[MAXN],actions;} State;
static void release(State*s,int n,const double*j){for(int i=0;i<n;i++)if(s->level[i]<0&&j[6*i]<=s->t+1e-9)s->level[i]=0;}
static int allowed(State*s,int i,double b,int n,const double*j,const double*z,double H,double B){if(i<0||i>=n||(s->attempt&(1<<i))||j[6*i]>s->t+1e-9)return 0;int pred=(int)j[6*i+4];if((s->done&pred)!=pred)return 0;double d=distance(s->zone,(int)j[6*i+3],z);return b>=.2-1e-9&&isfinite(b)&&s->cost+2+.1*b+.2*d<=B+1e-9&&s->t+d+.5+b<=H+1e-9;}
static void execute(State*s,int i,double b,const double*j,const double*z,const double*duration,double H){double d=distance(s->zone,(int)j[6*i+3],z),start=s->t+d+.5,p=duration[i];s->cost+=2+.1*b+.2*d;s->attempt|=1<<i;s->zone=(int)j[6*i+3];s->actions++;if(start+p>H+1e-9){s->C[i]=H;s->t=H;return;}s->done|=1<<i;s->C[i]=start+p;s->t=start+fmax(p,b);}
static void finish(State*s,int n,const double*j,const double*z,const double*duration,const double*pred,double H,double B,int maxactions,double alpha,double beta){
 for(int step=0;step<maxactions&&s->actions<maxactions&&s->t<H-1e-9;step++){
  release(s,n,j);int best=-1;double value=-1,next=H+1,future=-1;
  for(int i=0;i<n;i++)if(!(s->attempt&(1<<i))){int k=s->level[i]+1;const double*p=pred+(4*i+k)*5;double d=distance(s->zone,(int)j[6*i+3],z),start=fmax(s->t,j[6*i])+d+.5;double pon=probability((j[6*i+1]-start-beta)/alpha,p[1],p[2]);double cap=probability((H-start-beta)/alpha,p[1],p[2]);double score=(j[6*i+2]*(.02+pon)+.10*j[6*i+5]*cap)/sqrt(fmax(.2,p[0]+d+.5));
   int dep=(int)j[6*i+4];if((s->done&dep)!=dep)continue;
   if(j[6*i]>s->t+1e-9){if(j[6*i]<next)next=j[6*i];double fscore=score/sqrt(1.+(j[6*i]-s->t)/10.);if(fscore>future)future=fscore;continue;}
   if(allowed(s,i,p[3],n,j,z,H,B)&&score>value+1e-12){value=score;best=i;}
  }
  if(next<=H&&future>value*1.05&&s->actions+1<maxactions){s->t=next;s->actions++;continue;}
  if(best<0){double r=H+1;for(int i=0;i<n;i++)if(!(s->attempt&(1<<i))&&j[6*i]>s->t+1e-9&&j[6*i]<r)r=j[6*i];if(r<=H){s->t=r;s->actions++;continue;}break;}
  int k=s->level[best]+1;execute(s,best,pred[(4*best+k)*5+3],j,z,duration,H);
 }
}
API void evaluate(int n,int M,int A,const double*j,const double*z,const double*cur,const int*masks,const int*levels,const double*completions,const double*durations,const double*predictions,const int*actions,const double*values,double H,double B,int K,int maxactions,double alpha,double beta,double*out){
 for(int a=0;a<A;a++)for(int m=0;m<M;m++){
  State s={0};s.t=cur[0];s.cost=cur[1];s.zone=(int)cur[2];s.reviews=(int)cur[3];s.done=masks[0];s.attempt=masks[1];s.actions=masks[2];memcpy(s.level,levels,n*sizeof(int));memcpy(s.C,completions,n*sizeof(double));const double*d=durations+m*n,*p=predictions+m*n*4*5;
  int typ=actions[2*a],i=actions[2*a+1];double v=values[a];int ok=1;
  if(typ==1){if(allowed(&s,i,v,n,j,z,H,B))execute(&s,i,v,j,z,d,H);else ok=0;}
  else if(typ==2){if(i<0||i>=n||s.level[i]<0||s.level[i]>=2||(s.attempt&(1<<i))||s.reviews>=K||s.cost+1>B+1e-9||s.t+1>H+1e-9)ok=0;else{s.t+=1;s.cost+=1;s.reviews++;s.level[i]++;s.actions++;}}
  else if(typ==3){if(v>s.t+1e-9&&v<=H+1e-9){s.t=v;s.actions++;}else ok=0;}
  if(ok&&typ!=0)finish(&s,n,j,z,d,p,H,B,maxactions,alpha,beta);
  double*o=out+(a*M+m)*4;o[0]=o[1]=o[2]=0;o[3]=-s.cost;
  if(!ok){o[0]=-1e6;continue;}
  for(int k=0;k<n;k++){double w=j[6*k+2],due=j[6*k+1],C=(s.done&(1<<k))?s.C[k]:H;if(s.done&(1<<k)){o[1]+=w;if(C<=due+1e-9)o[0]+=w;}o[2]-=w*fmax(0.,C-due);}
 }
}
API void evaluate_routes(int n,int M,int R,const double*j,const double*z,const double*cur,const int*masks,const double*completions,const double*durations,const int*routes,double H,double B,double*out){
 for(int r=0;r<R;r++)for(int m=0;m<M;m++){
  State s={0};s.t=cur[0];s.cost=cur[1];s.zone=(int)cur[2];s.done=masks[0];s.attempt=masks[1];memcpy(s.C,completions,n*sizeof(double));const double*d=durations+m*n;
  for(int k=0;k<n&&s.t<H-1e-9;k++){int i=routes[r*n+k];if(i<0)break;if(s.attempt&(1<<i))continue;if(s.t<j[6*i])s.t=j[6*i];if(allowed(&s,i,.2,n,j,z,H,B))execute(&s,i,.2,j,z,d,H);}
  double*o=out+(r*M+m)*4;o[0]=o[1]=o[2]=0;o[3]=-s.cost;
  for(int i=0;i<n;i++){double w=j[6*i+2],due=j[6*i+1],C=(s.done&(1<<i))?s.C[i]:H;if(s.done&(1<<i)){o[1]+=w;if(C<=due+1e-9)o[0]+=w;}o[2]-=w*fmax(0.,C-due);}
 }
}

#include "native_extension.inc"
