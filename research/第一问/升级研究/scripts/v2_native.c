/* AI-assisted OpenAI Codex, 2026-11-20. Isotropic xyz, 1/2/3 derivatives. */
#include <math.h>

static void transition(int model,double h,double g,double q,int *dim,double *F,double *Q){
    for(int k=0;k<9;k++){F[k]=0.;Q[k]=0.;}
    if(model==0){*dim=1;F[0]=1.;Q[0]=q*h;return;}
    if(model<=2){
        *dim=2;double A,E,B;
        F[0]=1.;
        if(g<1e-8){A=h;E=1.;Q[0]=q*h*h*h/3.;Q[1]=Q[3]=q*h*h/2.;Q[4]=q*h;}
        else{
            E=exp(-g*h);A=-expm1(-g*h)/g;B=-expm1(-2*g*h)/(2*g);
            Q[0]=q*(h-2*A+B)/(g*g);Q[1]=Q[3]=q*(A-B)/g;Q[4]=q*B;
        }
        F[1]=A;F[4]=E;return;
    }
    *dim=3;F[0]=F[4]=F[8]=1.;F[1]=h;
    if(model==3 || g<1e-8){
        F[2]=h*h/2.;F[5]=h;
        Q[0]=q*pow(h,5)/20.;Q[1]=Q[3]=q*pow(h,4)/8.;
        Q[2]=Q[6]=q*pow(h,3)/6.;Q[4]=q*pow(h,3)/3.;
        Q[5]=Q[7]=q*h*h/2.;Q[8]=q*h;return;
    }
    F[8]=exp(-g*h);F[5]=-expm1(-g*h)/g;F[2]=(h-F[5])/g;
    /* Gauss-Legendre integration is accurate at frame-sized h; future Python
       uses the same SDE with an exact Van Loan exponential. */
    const double nodes[8]={-.9602898564975363,-.7966664774136267,-.5255324099163290,-.1834346424956498,.1834346424956498,.5255324099163290,.7966664774136267,.9602898564975363};
    const double weights[8]={.1012285362903763,.2223810344533745,.3137066458778873,.3626837833783620,.3626837833783620,.3137066458778873,.2223810344533745,.1012285362903763};
    for(int k=0;k<8;k++){
        double u=h*(nodes[k]+1)/2.,v=-expm1(-g*u)/g;
        double b[3]={(u-v)/g,v,exp(-g*u)},weight=q*h*weights[k]/2.;
        for(int i=0;i<3;i++)for(int j=0;j<3;j++)Q[3*i+j]+=weight*b[i]*b[j];
    }
}

__declspec(dllexport) int run_linear(int n,const double *t,const double *z,const int *bad,const int *gap,
     int model,double gamma,double q,double r,double vvar,double avar,double multiplier,double *out){
    double x[9]={0},P[9]={0};int dim=(model==0?1:(model<=2?2:3));
    for(int row=0;row<n;row++){
        if(row==0 || gap[row]){
            for(int k=0;k<9;k++){x[k]=0;P[k]=0;}
            for(int a=0;a<3;a++)x[a]=z[3*row+a];
            P[0]=r;if(dim>=2)P[4]=vvar;if(dim>=3)P[8]=avar;
            for(int k=0;k<9;k++){out[row*20+k]=x[k];out[row*20+9+k]=P[k];}
            out[row*20+18]=out[row*20+19]=NAN;continue;
        }
        double dt=t[row]-t[row-1];if(!(dt>0))return 1;
        double F[9],Q[9],xp[9]={0},PP[9]={0},K[3]={0};int d;
        transition(model,dt,gamma,q,&d,F,Q);
        for(int i=0;i<dim;i++){
            for(int a=0;a<3;a++)for(int k=0;k<dim;k++)xp[3*i+a]+=F[3*i+k]*x[3*k+a];
            for(int j=0;j<dim;j++){
                PP[3*i+j]=Q[3*i+j];
                for(int k=0;k<dim;k++)for(int l=0;l<dim;l++)PP[3*i+j]+=F[3*i+k]*P[3*k+l]*F[3*j+l];
            }
        }
        double rr=r*(bad[row]?multiplier:1.),S=PP[0]+rr,nu[3],norm=0;
        if(!(S>0) || !isfinite(S))return 2;
        for(int a=0;a<3;a++){nu[a]=z[3*row+a]-xp[a];norm+=nu[a]*nu[a];}
        for(int i=0;i<dim;i++)K[i]=PP[3*i]/S;
        for(int k=0;k<9;k++){x[k]=xp[k];P[k]=0;}
        for(int i=0;i<dim;i++){
            for(int a=0;a<3;a++)x[3*i+a]+=K[i]*nu[a];
            for(int j=0;j<dim;j++)P[3*i+j]=PP[3*i+j]-K[i]*PP[j]-K[j]*PP[3*i]+K[i]*K[j]*(PP[0]+rr);
        }
        for(int k=0;k<9;k++){out[row*20+k]=x[k];out[row*20+9+k]=P[k];}
        out[row*20+18]=norm/S;out[row*20+19]=.5*(norm/S+3*log(S)+3*log(2*3.14159265358979323846));
        if(!(P[0]>0) || !isfinite(x[0]))return 3;
    }
    return 0;
}
