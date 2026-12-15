/* 穷举 k 类型等分结构（邻居计数矩阵 n[i][j]，行和即度数 2..DMAX），
   要求支撑对称、连通、存在正权重 w 满足 w_i n_ij = w_j n_ji。
   目标 L = S - sigma*(平均度-4)，S 为覆盖树存活率（消息自 1-p 迭代到最小不动点）。
   输出 L 超过阈值的全部结构。用法: enum k DMAX sigma thresh [p] [part nparts] */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define K 5
static int k, DMAX, DMIN=1; static double sigma, thresh, pp=0.5; static int n[K][K]; static double w[K];
static long long cnt_bal=0, cnt_all=0; static double REF=-1, slo=-1e9, shi=1e9, best4=-1;
static int balance(void){
    int seen[K]={0}, st[K], top=0; w[0]=1; seen[0]=1; st[top++]=0; int vis=1;
    while(top){ int i=st[--top]; for(int j=0;j<k;j++) if(n[i][j]>0 && !seen[j]){ w[j]=w[i]*n[i][j]/n[j][i]; seen[j]=1; st[top++]=j; vis++; } }
    if(vis<k) return 0;
    for(int i=0;i<k;i++) for(int j=i+1;j<k;j++) if(n[i][j]>0 && fabs(w[i]*n[i][j]-w[j]*n[j][i])>1e-9*w[i]*n[i][j]) return 0;
    return 1;
}
static double eval(double *deg){
    double z[K][K], nz[K][K];
    for(int i=0;i<k;i++) for(int j=0;j<k;j++) z[i][j]=1-pp;
    for(int it=0; it<100000; it++){
        double diff=0;
        for(int i=0;i<k;i++){
            /* 进入 i 的全部消息之积，再除去回头那一条 */
            double P=1; for(int t=0;t<k;t++) for(int c=0;c<n[i][t];c++) P*=z[t][i];
            for(int j=0;j<k;j++) if(n[i][j]>0){ double v=1-pp+pp*P/z[j][i]; double d=fabs(v-z[i][j]); if(d>diff) diff=d; nz[i][j]=v; }
        }
        for(int i=0;i<k;i++) for(int j=0;j<k;j++) if(n[i][j]>0) z[i][j]=nz[i][j];
        if(diff<1e-15) break;
    }
    double W=0,F=0,D=0;
    for(int i=0;i<k;i++){ double P=1; int d=0; for(int t=0;t<k;t++){ d+=n[i][t]; for(int c=0;c<n[i][t];c++) P*=z[t][i]; } W+=w[i]; F+=w[i]*P; D+=w[i]*d; }
    *deg=D/W; return 1-F/W;
}
static void rec(int i, int j, int rowsum){
    if(i==k){ cnt_all++; if(!balance()) return; cnt_bal++; double deg; double S=eval(&deg); double L=S-sigma*(deg-4);
        if(REF>0){ if(deg>4+1e-9){ double sl=(S-REF)/(deg-4); if(sl>slo) slo=sl; } else if(deg<4-1e-9){ double sl=(REF-S)/(4-deg); if(sl<shi) shi=sl; } else if(S>best4) best4=S; }
        if(L>thresh){ printf("%.12f S=%.12f deg=%.9f |", L, S, deg); for(int a=0;a<k;a++){ printf(" w=%.6g[", w[a]); for(int b=0;b<k;b++) printf("%d%s", n[a][b], b<k-1?",":"]"); } printf("\n"); }
        return; }
    if(j==k){ if(rowsum<DMIN) return; if(i>0){ int prev=0; for(int t=0;t<k;t++) prev+=n[i-1][t]; if(rowsum<prev) return; } rec(i+1,0,0); return; }
    for(int v=0; v+rowsum<=DMAX; v++){
        if(j<i && ((v>0)!=(n[j][i]>0))) continue;   /* 支撑对称 */
        n[i][j]=v; rec(i,j+1,rowsum+v);
    }
}
int main(int argc,char**argv){
    k=atoi(argv[1]); DMAX=atoi(argv[2]); sigma=atof(argv[3]); thresh=atof(argv[4]); if(argc>5) pp=atof(argv[5]); if(pp<=0||pp>=1){ fprintf(stderr,"bad p\n"); return 1; }
    if(getenv("REF")) REF=atof(getenv("REF")); int part=0, nparts=1; if(argc>7){ part=atoi(argv[6]); nparts=atoi(argv[7]); }
    /* 按第一行的第一个元素与行和分片并行 */
    int idx=0;
    for(int a=0;a<=DMAX;a++) for(int b=0;a+b<=DMAX;b++){ if((idx++)%nparts!=part) continue; n[0][0]=a; n[0][1]=b; rec(0,2,a+b); }
    fprintf(stderr,"k=%d all=%lld balanced=%lld\n",k,cnt_all,cnt_bal); if(REF>0) fprintf(stderr,"REF=%.12f best4=%.12f slo=%.9f shi=%.9f\n",REF,best4,slo,shi); return 0;
}
