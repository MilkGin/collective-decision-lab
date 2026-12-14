// T=4 percolation on fixed small undirected graphs. Each seed is a 0-based index.
// Input: n m, then m edges, then number and list of triples. Every draw is shared
// across all supplied triples. In mode holdout, adjacent pairs are high and low.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <vector>
using namespace std;
struct Mask {
    uint64_t lo=0,hi=0;
    void add(Mask b){lo|=b.lo;hi|=b.hi;}
};
struct RNG{
    uint64_t s;
    uint64_t word() {
        uint64_t x=(s+=0x9e3779b97f4a7c15ULL);
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x=(x^(x>>27))*0x94d049bb133111ebULL;
        return x^(x>>31);
    }
};
int main(int argc,char** argv){
    assert(argc==5);
    const int mode=atoi(argv[1]), loops=atoi(argv[2]),numerator=atoi(argv[3]);
    RNG rng{strtoull(argv[4],nullptr,10)};
    int n,m,k;assert(scanf("%d%d",&n,&m)==2 && n<=128);
    vector<array<int,2>> edge(m),live(m);
    for(auto& e:edge)assert(scanf("%d%d",&e[0],&e[1])==2);
    assert(scanf("%d",&k)==1);
    vector<array<int,3>> triples(k);
    for(auto& x:triples) assert(scanf("%d%d%d",&x[0],&x[1],&x[2])==3);
    vector<Mask> init(n),reach(n),next(n);
    for(int i=0;i<n;i++){
        if(i<64)init[i].lo=1ull<<i;
        else init[i].hi=1ull<<(i-64);
    }
    vector<int> count(k),sum(k),s2sum(k);
    vector<long long> dsq(k/2);
    int r=0;
    auto nr=[&](int j){
        auto &t=triples[j];
        auto a=reach[t[0]],b=reach[t[1]],c=reach[t[2]];
        return __builtin_popcountll(a.lo|b.lo|c.lo)+__builtin_popcountll(a.hi|b.hi|c.hi);
    };
    for(int z=0;z<loops;z++){
        r=0;
        for(auto e:edge) if(int(rng.word()>>62)<numerator)live[r++]=e;
        reach=init;
        for(int t=1;t<=4;t++){
            next=reach;
            for(int i=0;i<r;i++){
                auto e=live[i];next[e[0]].add(reach[e[1]]);next[e[1]].add(reach[e[0]]);
            }
            swap(reach,next);
            if(mode==1 && t==2)
                for(int j=0;j<k;j++)s2sum[j]+=nr(j);
        }
        for(int j=0;j<k;j++){count[j]=nr(j);sum[j]+=count[j];}
        if(mode==1)
            for(int j=0;j<k;j+=2){int d=count[j]-count[j+1];dsq[j/2]+=d*d;}
    }
    if(mode==0){for(int j=0;j<k;j++)printf("%d\n",sum[j]);}
    else{
        for(int j=0;j<k;j+=2)
            printf("%d %d %lld %d %d\n",sum[j],sum[j+1],dsq[j/2],s2sum[j],s2sum[j+1]);
    }
}
