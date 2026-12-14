// Independent O.R.E.-inspired implementation. One directed attempt, 27 times per step.
// Compare a fixed layout against a random permutation of the SAME people.
// Usage ./simulate [batches=16] [reps=512] [reply=0] [base_seed=4147001] < orbits.csv
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdint>
#include <iostream>
#include <iomanip>
#include <sstream>
#include <string>
#include <vector>
#include <omp.h>
using namespace std;
struct RNG {
    uint64_t state;
    uint64_t draw() { // SplitMix64
        uint64_t z=(state+=0x9e3779b97f4a7c15ULL);
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        return z^(z>>31);
    }
    double u() {return ((draw()>>12)+.5)*0x1p-52;}
    int pick(int n) {return ((draw()>>32)*n)>>32;}
};
constexpr int N=81;
double trial(const string &s,RNG &g,bool reply,const vector<int>& adj) {
    int perm[N], nbr[2][N][4];
    double t[N],ib[N],alpha[N],beta[N], x[2][N];
    for(int i=0;i<N;i++){
        perm[i]=i;swap(perm[i],perm[g.pick(i+1)]);
        t[i]=g.u();ib[i]=1/g.u();x[0][i]=x[1][i]=g.u();
        alpha[i]=s[i]=='N'?1.:.5;beta[i]=s[i]=='H'?.5:0.;
    }
    for(int i=0;i<N;i++)for(int d=0;d<4;d++){
        int j=adj[4*i+d];
        nbr[0][i][d]=j; nbr[1][perm[i]][d]=perm[j];
    }
    for(int step=0;step<60;step++){
        for(int z=0;z<2;z++)for(int i=0;i<N;i++)
            x[z][i]=alpha[i]*(x[z][i]+t[i]*(.8-x[z][i]))+beta[i];
        for(int r=0;r<N;r++){
            int i=g.pick(N),d=g.pick(4);
            double u=g.u(),v=reply?g.u():0;
            for(int z=0;z<2;z++){
                int j=nbr[z][i][d];double a=x[z][i], b=x[z][j];
                if(u<pow(b,ib[j]))x[z][i]=alpha[i]*(b+t[i]*(a-b))+beta[i];
                if(reply && v<pow(a,ib[i]))x[z][j]=alpha[j]*(a+t[j]*(b-a))+beta[j];
            }
        }
    }
    double D=0;
    for(int i=0;i<N;i++)D+=(x[0][i]-x[1][i])*(s[i]=='N'?1:s[i]=='L'?-1:0);
    return D/27;
}
int main(int argc,char**argv){
    int nb=argc>1?stoi(argv[1]):16, reps=argc>2?stoi(argv[2]):512;
    bool reply=argc>3?stoi(argv[3]):0;
    uint64_t base=argc>4?stoull(argv[4]):4147001;
    vector<string> s;vector<vector<int>> net;string line; getline(cin,line);
    while(getline(cin,line)){if(!line.empty()){s.push_back(line.substr(0,N));istringstream input(line.substr(N));net.emplace_back(4*N);for(int &u:net.back())if(!(input>>u))return 2;}}
    vector<string> out(s.size());
    cout<<"layout,batch,reps,seed,reply,mean,second_moment\n";
    #pragma omp parallel for schedule(dynamic)
    for(int k=0;k<(int)s.size();k++){
        ostringstream os;os<<setprecision(14);
        for(int b=0;b<nb;b++){
            uint64_t seed=base+1000*k+b;
            RNG g{seed};double sum=0,sq=0;
            for(int j=0;j<reps;j++){double D=trial(s[k],g,reply,net[k]);sum+=D;sq+=D*D;}
            os<<k<<","<<b<<","<<reps<<","<<seed<<","<<reply<<","<<sum/reps<<","<<sq/reps<<"\n";
        }
        out[k]=os.str();
        if(k%100==0)cerr<<k<<"/"<<s.size()<<"\n";
    }
    for(auto &o:out)cout<<o;
}
