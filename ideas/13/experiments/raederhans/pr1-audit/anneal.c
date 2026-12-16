/* 在 N 点多重图（允许自环、重边）上对拉格朗日目标做模拟退火：
   L = 覆盖树存活率 - sigma*(平均度-4)。每个点视为一个类型（单位权重）。
   用法: anneal N seed steps sigma fixed(0/1) [p]  ; fixed=1 时边数恒为 2N（只做换端点）。 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MAXN 256
#define MAXE 2048
static int N, M; static int eu[MAXE], ev[MAXE];
static double msg[2*MAXE], P[MAXN], pp = 0.5;
static unsigned long long s[2];
static inline unsigned long long rnd(void){ unsigned long long a=s[0],b=s[1]; s[0]=b; a^=a<<23; s[1]=a^b^(a>>17)^(b>>26); return s[1]+b; }
static inline double urand(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static double eval(double sigma){
    for(int i=0;i<2*M;i++) msg[i]=1-pp;
    for(int it=0; it<20000; it++){
        for(int u=0;u<N;u++) P[u]=1.0;
        for(int e=0;e<M;e++){ P[ev[e]]*=msg[2*e]; P[eu[e]]*=msg[2*e+1]; }
        double diff=0;
        for(int e=0;e<M;e++){
            double a=1-pp+pp*P[eu[e]]/msg[2*e+1], b=1-pp+pp*P[ev[e]]/msg[2*e];
            double d1=fabs(a-msg[2*e]), d2=fabs(b-msg[2*e+1]); if(d1>diff)diff=d1; if(d2>diff)diff=d2;
            msg[2*e]=a; msg[2*e+1]=b;
        }
        if(diff<1e-15) break;
    }
    for(int u=0;u<N;u++) P[u]=1.0;
    for(int e=0;e<M;e++){ P[ev[e]]*=msg[2*e]; P[eu[e]]*=msg[2*e+1]; }
    double f=0; for(int u=0;u<N;u++) f+=P[u];
    return 1-f/N - sigma*(2.0*M/N-4.0);
}
int main(int argc,char**argv){
    N=atoi(argv[1]); unsigned long long seed=strtoull(argv[2],0,10); long steps=atol(argv[3]);
    double sigma=atof(argv[4]); int fixed=atoi(argv[5]); if(argc>6) pp=atof(argv[6]);
    s[0]=seed*0x9E3779B97F4A7C15ULL+1; s[1]=seed^0xD1B54A32D192ED03ULL; for(int i=0;i<20;i++) rnd();
    M=2*N; for(int e=0;e<M;e++){ eu[e]=rnd()%N; ev[e]=rnd()%N; }
    if(argc>7 && strcmp(argv[7],"-")){ FILE*fp=fopen(argv[7],"r"); int n2; if(fscanf(fp,"%d %d",&n2,&M)!=2||n2!=N) return 2; for(int e=0;e<M;e++) if(fscanf(fp,"%d %d",&eu[e],&ev[e])!=2) return 3; fclose(fp); }
    double cur=eval(sigma), best=cur; static int bu[MAXE], bv[MAXE]; int bM=M;
    memcpy(bu,eu,sizeof eu); memcpy(bv,ev,sizeof ev);
    double T0=3e-4, T1=2e-8; if(argc>9){ T0=atof(argv[8]); T1=atof(argv[9]); }
    for(long t=0;t<steps;t++){
        double T=T0*pow(T1/T0,(double)t/steps);
        int kind = fixed? (rnd()%2) : (rnd()%5);   /* 0 换端点 1 双边交换 2 加边 3 删边 4 换端点 */
        int e=rnd()%M, su=eu[e], sv=ev[e], e2=-1, s2u=0, s2v=0, oldM=M;
        if(kind==0||kind==4){ if(rnd()&1) eu[e]=rnd()%N; else ev[e]=rnd()%N; }
        else if(kind==1){ e2=rnd()%M; s2u=eu[e2]; s2v=ev[e2]; if(rnd()&1){ ev[e]=s2v; ev[e2]=sv; } else { ev[e]=s2u; eu[e2]=sv; } }
        else if(kind==2){ if(M>=MAXE||2.0*M/N>5.0) continue; eu[M]=rnd()%N; ev[M]=rnd()%N; M++; }
        else { if(2.0*M/N<3.0) continue; eu[e]=eu[M-1]; ev[e]=ev[M-1]; e2=M-1; s2u=eu[M-1]; s2v=ev[M-1]; M--; }
        double nw=eval(sigma);
        if(nw>=cur || urand()<exp((nw-cur)/T)){ cur=nw; if(cur>best){ best=cur; bM=M; memcpy(bu,eu,sizeof eu); memcpy(bv,ev,sizeof ev);} }
        else { /* 撤销 */
            if(kind==0||kind==4){ eu[e]=su; ev[e]=sv; }
            else if(kind==1){ eu[e]=su; ev[e]=sv; eu[e2]=s2u; ev[e2]=s2v; }
            else if(kind==2){ M=oldM; }
            else { M=oldM; eu[M-1]=s2u; ev[M-1]=s2v; eu[e]=su; ev[e]=sv; }
        }
    }
    printf("%.12f N=%d M=%d seed=%llu deg=%.6f |", best, N, bM, seed, 2.0*bM/N);
    for(int e=0;e<bM;e++) printf(" %d-%d", bu[e], bv[e]);
    printf("\n"); return 0;
}
