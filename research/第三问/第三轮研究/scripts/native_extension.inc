#define NF 20
static void feature3(State*s,int n,const double*j,const double*z,const double*pred,double H,double B,double alpha,double beta,double*x){
 memset(x,0,NF*sizeof(double));double W=0;for(int i=0;i<n;i++)W+=j[6*i+2];x[0]=1;x[1]=fmax(0,H-s->t)/H;x[2]=fmax(0,B-s->cost)/B;
 for(int i=0;i<n;i++){double w=j[6*i+2]/W;if(s->attempt&(1<<i)){if((s->done&(1<<i))&&s->C[i]<=j[6*i+1]+1e-9)x[19]+=w;continue;}
  int k=s->level[i]+1,ready=(s->done&(int)j[6*i+4])==(int)j[6*i+4];const double*p=pred+(4*i+k)*5;double d=distance(s->zone,(int)j[6*i+3],z),start=fmax(s->t,j[6*i])+d+.5,slack=(j[6*i+1]-start-p[0])/H;double pon=probability((j[6*i+1]-start-beta)/alpha,p[1],p[2]);
  x[3]+=w;x[4]+=w*ready;x[5]+=w*(j[6*i]>s->t+1e-9);x[6]+=w*pon;x[7]+=w*pon*ready;x[8]+=w*p[4]/H;x[9]+=w*p[0]/H;x[10]+=w*fmax(0.,fmin(1.,slack));x[11]+=w*fmin(1.,fmax(0.,-slack));x[12]=fmax(x[12],w*pon/sqrt(fmax(.2,p[0]+d+.5)));x[13]+=1./n;x[14]+=j[6*i+5]/(W*n);x[15]+=w*allowed(s,i,.2,n,j,z,H,B);x[16]+=w*(j[6*i]>s->t&&j[6*i]<=s->t+10);x[17]+=w*(j[6*i+1]>=s->t&&j[6*i+1]<=s->t+10);x[18]+=w*d/3.;
 }
 if(s->t>=H-1e-9||s->cost+2.02>B+1e-9)x[3]=0.;
}
static double score3(State*s,int i,int policy,int n,const double*j,const double*z,const double*p,double H,double alpha,double beta){
 double d=distance(s->zone,(int)j[6*i+3],z),start=fmax(s->t,j[6*i])+d+.5,pon=probability((j[6*i+1]-start-beta)/alpha,p[1],p[2]),cap=probability((H-start-beta)/alpha,p[1],p[2]),w=j[6*i+2],desc=j[6*i+5],work=fmax(.2,p[0]+d+.5),slack=j[6*i+1]-start-p[0];
 if(policy==1)return (w*(.02+pon)+.10*desc*cap)/work;
 if(policy==2)return (w*(.02+pon)+.50*desc*cap)/sqrt(work);
 if(policy==3)return (w*(.01+pon)+.25*desc*cap)*(1.+2.*pon*(1.-pon))/pow(work,.75);
 if(policy==4)return (w*(.005+pon)+.15*desc*cap)/sqrt(fmax(1.,j[6*i+1]-s->t))*pow(work,-.25);
 if(policy==5)return (w*(.02+pon)+.35*desc*cap)/sqrt(fmax(.2,p[0]+.35*d+.5))*(slack>=0?1.+1./(1.+slack/10.):.7);
 return (w*(.02+pon)+.10*desc*cap)/sqrt(work);
}
static void finish3(State*s,int n,const double*j,const double*z,const double*duration,const double*pred,double H,double B,double alpha,double beta,int policy,int depth,int origin,double*x,double*ops){
 int captured=0;
 for(int step=0;step<200&&s->actions<200&&s->t<H-1e-9;step++){
  release(s,n,j);if(!captured&&s->actions-origin>=depth){feature3(s,n,j,z,pred,H,B,alpha,beta,x);captured=1;}
  int best=-1;double value=-1,next=H+1,future=-1;
  for(int i=0;i<n;i++)if(!(s->attempt&(1<<i))){const double*p=pred+(4*i+s->level[i]+1)*5;double score=score3(s,i,policy,n,j,z,p,H,alpha,beta);*ops+=1;
   if((s->done&(int)j[6*i+4])!=(int)j[6*i+4])continue;
   if(j[6*i]>s->t+1e-9){if(j[6*i]<next)next=j[6*i];double fs=score/sqrt(1.+(j[6*i]-s->t)/10.);if(fs>future)future=fs;continue;}
   if(allowed(s,i,p[3],n,j,z,H,B)&&score>value+1e-12){value=score;best=i;}
  }
  if(policy!=1&&next<=H&&future>value*1.05&&s->actions+1<200){s->t=next;s->actions++;continue;}
  if(best<0){double r=H+1;for(int i=0;i<n;i++)if(!(s->attempt&(1<<i))&&j[6*i]>s->t+1e-9&&j[6*i]<r)r=j[6*i];if(r<=H){s->t=r;s->actions++;continue;}break;}
  execute(s,best,pred[(4*best+s->level[best]+1)*5+3],j,z,duration,H);
 }
 if(!captured){release(s,n,j);feature3(s,n,j,z,pred,H,B,alpha,beta,x);}
}
API void evaluate3(int n,int M,int A,int P,const double*j,const double*z,const double*cur,const int*masks,const int*levels,const double*completions,const double*durations,const double*predictions,const int*actions,const double*values,const int*policies,int depth,double H,double B,double alpha,double beta,double*out){
 for(int h=0;h<P;h++)for(int a=0;a<A;a++)for(int m=0;m<M;m++){
  State s={0};s.t=cur[0];s.cost=cur[1];s.zone=(int)cur[2];s.reviews=(int)cur[3];s.done=masks[0];s.attempt=masks[1];s.actions=masks[2];int origin=s.actions;memcpy(s.level,levels,n*sizeof(int));memcpy(s.C,completions,n*sizeof(double));const double*d=durations+m*n,*p=predictions+m*n*4*5;double*o=out+((h*A+a)*M+m)*(NF+5);memset(o,0,(NF+5)*sizeof(double));int typ=actions[2*a],i=actions[2*a+1],ok=1;double v=values[a];
  if(typ==1){if(allowed(&s,i,v,n,j,z,H,B))execute(&s,i,v,j,z,d,H);else ok=0;}
  else if(typ==3){if(v>s.t+1e-9&&v<=H+1e-9){s.t=v;s.actions++;}else ok=0;}
  if(ok&&typ!=0)finish3(&s,n,j,z,d,p,H,B,alpha,beta,policies[h],depth,origin,o+4,o+NF+4);
  if(typ==0){feature3(&s,n,j,z,p,H,B,alpha,beta,o+4);o[7]=0.;}
  o[3]=-s.cost;if(!ok){o[0]=-1e6;continue;}
  for(int k=0;k<n;k++){double w=j[6*k+2],due=j[6*k+1],C=(s.done&(1<<k))?s.C[k]:H;if(s.done&(1<<k)){o[1]+=w;if(C<=due+1e-9)o[0]+=w;}o[2]-=w*fmax(0.,C-due);}
 }
}
static void utility3(State*s,int n,const double*j,double H,double*out){memset(out,0,4*sizeof(double));out[3]=-s->cost;for(int k=0;k<n;k++){double w=j[6*k+2],C=(s->done&(1<<k))?s->C[k]:H;if(s->done&(1<<k)){out[1]+=w;if(C<=j[6*k+1]+1e-9)out[0]+=w;}out[2]-=w*fmax(0.,C-j[6*k+1]);}}
static int better3(const double*a,const double*b){for(int k=0;k<4;k++){double d=round((a[k]-b[k])*1e10)/1e10;if(d>0)return 1;if(d<0)return 0;}return 0;}
/* Two-step conditional improvement is restricted to unchanged disclosure epochs.
   Other tasks are independent; disjoint inner particles do not expose the outer duration. */
API void deep3(int n,int M,int A,int outer,int inner,const double*j,const double*z,const double*cur,const int*masks,const int*levels,const double*completions,const double*durations,const double*predictions,const int*actions,const double*values,double H,double B,double alpha,double beta,double*out){
 for(int a=0;a<A;a++)for(int m=0;m<outer;m++){
  State s={0};s.t=cur[0];s.cost=cur[1];s.zone=(int)cur[2];s.reviews=(int)cur[3];s.done=masks[0];s.attempt=masks[1];s.actions=masks[2];memcpy(s.level,levels,n*sizeof(int));memcpy(s.C,completions,n*sizeof(double));int typ=actions[2*a],i=actions[2*a+1];double*o=out+(a*outer+m)*6;memset(o,0,6*sizeof(double));const double*od=durations+m*n,*op=predictions+m*n*4*5;
  if(typ!=1||!allowed(&s,i,values[a],n,j,z,H,B))continue;execute(&s,i,values[a],j,z,od,H);release(&s,n,j);
  int changed=0;for(int k=0;k<n;k++)if(k!=i&&s.level[k]!=levels[k])changed=1;
  if(changed||s.t>=H-1e-9)continue;
  int candidates[MAXN+2],count=0;double score[MAXN];for(int k=0;k<n;k++)score[k]=allowed(&s,k,.2,n,j,z,H,B)?score3(&s,k,0,n,j,z,op+(4*k+s.level[k]+1)*5,H,alpha,beta):-1.;
  for(int rank=0;rank<2;rank++){int best=-1;double val=-1;for(int k=0;k<n;k++)if(score[k]>val){val=score[k];best=k;}if(best>=0&&val>=0){candidates[count++]=best;score[best]=-1;}}
  double next=H+1;for(int k=0;k<n;k++)if(!(s.attempt&(1<<k))&&j[6*k]>s.t+1e-9&&j[6*k]<next)next=j[6*k];if(next<=H)candidates[count++]=-2;candidates[count++]=-1;
  double bestval[4]={-1e20,-1e20,-1e20,-1e20};int selected=-1;
  for(int c=0;c<count;c++){double val[4]={0};int child=candidates[c];for(int q=0;q<inner;q++){int mm=(M/2+q) % M;State ss=s;const double*d=durations+mm*n,*p=predictions+mm*n*4*5;
    if(child>=0)execute(&ss,child,.2,j,z,d,H);else if(child==-2){ss.t=next;ss.actions++;}
    if(child!=-1){double scratch[NF],ops=0;finish3(&ss,n,j,z,d,p,H,B,alpha,beta,0,0,ss.actions,scratch,&ops);o[4]+=ops;}o[5]+=1;
    double u[4];utility3(&ss,n,j,H,u);for(int k=0;k<4;k++)val[k]+=u[k]/inner;
   }if(better3(val,bestval)){memcpy(bestval,val,4*sizeof(double));selected=child;}}
  State base=s,deep=s;double scratch[NF],ops=0;finish3(&base,n,j,z,od,op,H,B,alpha,beta,0,0,base.actions,scratch,&ops);o[4]+=ops;o[5]+=1;
  if(selected>=0)execute(&deep,selected,.2,j,z,od,H);else if(selected==-2){deep.t=next;deep.actions++;}
  if(selected!=-1){ops=0;finish3(&deep,n,j,z,od,op,H,B,alpha,beta,0,0,deep.actions,scratch,&ops);o[4]+=ops;o[5]+=1;}
  double u0[4],u1[4];utility3(&base,n,j,H,u0);utility3(&deep,n,j,H,u1);for(int k=0;k<4;k++)o[k]=u1[k]-u0[k];
 }
}
