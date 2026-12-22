// Exact tree and one-extra-edge certificate. See LEFT.md.
// The largest length is 97. All polynomial digits are signed.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <map>
#include <utility>
#include <vector>
#include <gmpxx.h>
#ifdef NDEBUG
#error Assertions must be enabled.
#endif
using namespace std;
using Z=mpz_class;
using Word=array<pair<int,int>,5>;
using Vec=vector<Z>;
using Edge=pair<int,int>;
constexpr int cap=99, bits=704;
int N;
Z binom[cap+1][cap+1], packed[cap+1][6];
int C(int k){return k*(k-1)/2;}
Z power(long v,int k){
    Z z;
    mpz_ui_pow_ui(z.get_mpz_t(),v,k);
    return z;
}
const vector<Edge> hosts[6]={
    {{0,1},{2,3}}, {{0,1},{0,2}},
    {{0,1},{0,2},{0,3}}, {{0,1},{0,2},{1,2}},
    {{0,1},{0,2},{1,3}}, {{0,1},{0,2},{3,4}}
};
// Collapse each component of a forest, choosing one endpoint for
// the extra factor produced by the weighted Cayley formula.
map<Word,int> shifts(int graph,int j){
    auto& edges=hosts[graph];
    map<Word,int> ans;
    for(int mask=0;mask<1<<edges.size();mask++){
        if(__builtin_popcount(mask)!=j)continue;
        int id[5]={0,1,2,3,4};
        Word w{};
        bool cycle=false;
        for(int h=0;h<int(edges.size());h++){
            auto [x,y]=edges[h];
            ++w[x].first; ++w[y].first;
            if(!(mask>>h&1))continue;
            ++w[x].second; ++w[y].second;
            int a=id[x],b=id[y];
            if(a==b)cycle=true;
            for(int &k:id)if(k==b)k=a;
        }
        if(cycle)continue;
        map<int,vector<int>> components;
        for(int i=0;i<5;i++)if(w[i].second){
            --w[i].second;
            components[id[i]].push_back(i);
        }
        vector<Word> choices{w};
        for(auto& kv:components){
            vector<Word> next;
            for(int i:kv.second)for(auto v:choices){
                ++v[i].second;
                next.push_back(v);
            }
            choices.swap(next);
        }
        for(auto v:choices){
            sort(v.begin(),v.end());
            ans[v]+=(j%2?-1:1);
        }
    }
    return ans;
}
// Choose the positions of the extra letter. One shift multiplies by
// the appropriate power of G=1/p (encoded as 2^bits).
Vec append(const Vec& prev,int r,int b){
    int m=int(prev.size())-1;
    Vec out(m+1);
    Z tmp;
    for(int i=0;i<=m;i++)for(int k=0;k<=i;k++){
        int u=k+b;
        mpz_mul_2exp(tmp.get_mpz_t(),prev[i-k].get_mpz_t(),bits*(C(u)+r*u));
        mpz_addmul(out[i].get_mpz_t(),tmp.get_mpz_t(),binom[i][k].get_mpz_t());
    }
    return out;
}
void accumulate(int graph,int j,Vec& results){
    int m=N-2-j;
    Vec data(m+1);
    for(auto [v,weight]:shifts(graph,j)){
        Vec w(m+1);w[0]=1;
        for(auto [r,b]:v)w=append(w,r,b);
        for(int i=0;i<=m;i++)data[i]+=weight*w[i];
    }
    for(int n=5;n<=N;n++){
        if(n>=17)results[n]=data[n-2-j];
        if(n<N)data=append(data,0,0);
    }
}
Vec unpack(Z a,int d){
    Vec out(d+1);
    Z base=Z(1)<<bits;
    for(int i=d;i>=0;i--){
        out[i]=a&(base-1);a>>=bits;
        assert(out[i]<base/2);
    }
    assert(a==0);
    return out;
}
Z sum(const Vec& a){
    Z x=0; for(auto& y:a)x+=y;
    return x;
}
void check(int n){
    int L=n-2;
    auto& a=packed[n];
    // 2L-2-r_u-r_v is 2L-4 for 03 and 12, 2L-3 for 13,
    // and 2L-2 for 34. Align from the largest power of p.
    Z w=((a[2]*(n-3)+a[3])<<(2*bits))+((a[4]*(2*(n-3)))<<bits)+a[5]*C(n-3);
    int d=1+C(L);
    auto A=unpack(a[0],d),B=unpack(a[1],d),J=unpack(w,d+2*L-2);
    assert(A[0]==8 && B[0]==0 && J[0]==0);
    assert(sum(A)==L*L*power(n,n-4));
    assert(sum(B)==(n-1)*(n-3)*power(n,n-4));
    assert(sum(J)==(C(n)-n-1)*sum(B));
    const long scale=10000000;
    long lo=scale/2,hi=scale;
    Z target=power(scale,5*n);
    while(lo+1<hi){
        long x=(lo+hi)/2;
        if(power(x,5*n)*power(n,9)<target)lo=x;else hi=x;
    }
    assert(power(hi,5*n)*power(n,9)>=target);
    Z prefix=0,f=1;
    for(int i=1;i<int(J.size());i++){
        Z h=(1-n)*J[i];
        if(i<=d)h+=n*(B[i]-A[i]);
        if(i==1)h-=16*n;
        prefix=scale*prefix+h*f;
        if(prefix<=0){
            cerr<<"unresolved n="<<n<<" i="<<i<<endl;
            abort();
        }
        f*=hi;
    }
    cout<<n<<" "<<hi<<"/"<<scale<<" "<<J.size()-1<<" positive partial sums"<<endl;
}
int main(int argc,char **argv){
    N=argc==2?stoi(argv[1]):cap;
    assert(17<=N && N<=cap);
    for(int i=0;i<=N;i++){
        binom[i][0]=binom[i][i]=1;
        for(int j=1;j<i;j++)binom[i][j]=binom[i-1][j]+binom[i-1][j-1];
    }
    #pragma omp parallel for schedule(dynamic)
    for(int u=0;u<24;u++){
        int graph=u/4,j=u%4;
        if(j>int(hosts[graph].size()))continue;
        Vec vals(N+1);
        accumulate(graph,j,vals);
        #pragma omp critical
        for(int n=17;n<=N;n++)packed[n][graph]+=vals[n];
    }
    for(int n=17;n<=N;n++)check(n);
}
