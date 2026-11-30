// AI-assisted implementation: OpenAI Codex, 2026-11-20. Isotropic 6D KF.
#include <math.h>
#include <stdbool.h>

static void transition(double dt,double gamma,double q,double *aA,double *aE,
                       double *aqpp,double *aqpv,double *aqvv){
    double A,E,qpp,qpv,qvv;
    if(gamma<1e-8){
        A=dt; E=1.0; qpp=q*dt*dt*dt/3.; qpv=q*dt*dt/2.; qvv=q*dt;
    }else{
        E=exp(-gamma*dt);
        A=-expm1(-gamma*dt)/gamma;
        double B=-expm1(-2.*gamma*dt)/(2.*gamma);
        qpp=q*(dt-2.*A+B)/(gamma*gamma);
        qpv=q*(A-B)/gamma; qvv=q*B;
    }
    *aA=A;*aE=E;*aqpp=qpp;*aqpv=qpv;*aqvv=qvv;
}

#ifdef __cplusplus
extern "C"
#endif
__declspec(dllexport)
int run_kf(int n,const double *t,const double *z,const int *bad,const int *gap,
           double q,double r,double vvar,double multiplier,int drop_bad,
           double qgain,double ascale,double threshold,double gamma,double *out){
    double p[3]={0,0,0},v[3]={0,0,0},a=r,b=0,c=vvar,acc=0;
    bool initialized=false;
    for(int i=0;i<n;i++){
        bool finite=isfinite(z[3*i])&&isfinite(z[3*i+1])&&isfinite(z[3*i+2]);
        if(!initialized || gap[i]){
            if(!finite) return 1;
            for(int k=0;k<3;k++){p[k]=z[3*i+k];v[k]=0;}
            a=r;b=0;c=vvar;acc=0;initialized=true;
            for(int k=0;k<3;k++){out[14*i+k]=p[k];out[14*i+3+k]=v[k];}
            out[14*i+6]=a;out[14*i+7]=b;out[14*i+8]=c;
            out[14*i+9]=NAN;out[14*i+10]=q;out[14*i+11]=r;
            out[14*i+12]=NAN;out[14*i+13]=acc;
            continue;
        }
        double dt=t[i]-t[i-1]; if(!(dt>0)) return 2;
        double qe=q*(1.+qgain*fmin(10.,acc/fmax(ascale,1e-12)));
        double A,E,qpp,qpv,qvv;transition(dt,gamma,qe,&A,&E,&qpp,&qpv,&qvv);
        double ap=a+2*A*b+A*A*c+qpp;
        double bp=E*(b+A*c)+qpv, cp=E*E*c+qvv;
        double pp[3],vp[3],nu[3],norm=0;
        for(int k=0;k<3;k++){
            pp[k]=p[k]+A*v[k];vp[k]=E*v[k];nu[k]=z[3*i+k]-pp[k];norm+=nu[k]*nu[k];
        }
        double rr=r*(bad[i]?multiplier:1.0),ss=ap+rr;
        if(!(ss>0) || !isfinite(ss)) return 3;
        double nis=finite?norm/ss:NAN;
        // Score pre-update predictive density; never a density with y-dependent R.
        double nll=finite?0.5*(nis+3.*log(ss)+3.*log(2.*3.14159265358979323846)):NAN;
        if(finite && !(drop_bad && bad[i])){
            double w=fmin(1.,sqrt(threshold/fmax(nis,1e-12)));
            rr/=fmax(w,1e-12);ss=ap+rr;
            double kp=ap/ss,kv=bp/ss,one=1.-kp;
            for(int k=0;k<3;k++){p[k]=pp[k]+kp*nu[k];v[k]=vp[k]+kv*nu[k];}
            // Joseph covariance update, scalar 2x2 block on each axis.
            a=one*one*ap+kp*kp*rr;
            b=one*(bp-kv*ap)+kp*kv*rr;
            c=cp-2.*kv*bp+kv*kv*ap+kv*kv*rr;
        }else{
            for(int k=0;k<3;k++){p[k]=pp[k];v[k]=vp[k];}
            a=ap;b=bp;c=cp;
        }
        double da=0;for(int k=0;k<3;k++){
            double dv=(v[k]-out[14*(i-1)+3+k])/dt;da+=dv*dv;
        }
        double alpha=-expm1(-dt/0.2);acc=(1.-alpha)*acc+alpha*sqrt(da);
        double nextq=q*(1.+qgain*fmin(10.,acc/fmax(ascale,1e-12)));
        if(!(a>0 && c>0 && a*c-b*b>=-1e-8*fmax(1.,a*c))) return 4;
        for(int k=0;k<3;k++){out[14*i+k]=p[k];out[14*i+3+k]=v[k];}
        out[14*i+6]=a;out[14*i+7]=b;out[14*i+8]=c;
        out[14*i+9]=nis;out[14*i+10]=nextq;out[14*i+11]=rr;
        out[14*i+12]=nll;out[14*i+13]=acc;
    }
    return 0;
}
