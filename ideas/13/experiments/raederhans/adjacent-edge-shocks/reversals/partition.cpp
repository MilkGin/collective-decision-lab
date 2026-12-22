// Exact signed partition computation on near-complete graphs. See BLOCKS.md.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <map>
#include <cstring>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <utility>
#include <vector>
#include <gmpxx.h>
using namespace std;
using U = uint64_t;
using Z = mpz_class;
constexpr int MAXN=16;
int n, width[MAXN+1], binom[MAXN+1][MAXN+1];

int C(int j){return j*(j-1)/2;}
int gain(int d,int k){return C(n-1-d)-C(n-1-d-k);}
struct Row {
    U a=0;
    int r=0;
    void put(int d,int k=1){
        assert(d>=0 && d<16 && r+k<=16);
        for(int j=0;j<k;j++) a=(a<<4)|d;
        r+=k;
    }
    int pop(){int d=a&15; a>>=4; --r; return d;}
    void add(int d){
        int j=0;
        U b=a;
        while(j<r && (b&15)>(unsigned)d){++j; b>>=4;}
        U mask=(U(1)<<(4*j))-1;
        a=(((b<<4)|d)<<(4*j))|(a&mask);
        ++r;
    }
};
// Iterate all choices of a submultiset, smallest defect first.
template<class Func> void visit(Row x, Row y, Row z, long w, const Func &cb){
    if(!x.r){cb(y,z,w);return;}
    int d=x.a>>(4*(x.r-1)), k=1;
    while(k<x.r && int(x.a>>(4*(x.r-1-k))&15)==d) ++k;
    x.r-=k;
    x.a&=(U(1)<<(4*x.r))-1;
    for(int b=0;b<=k;b++){
        auto a=y,c=z;
        a.put(d,k-b); c.put(d,b);
        visit(x,a,c,w*binom[k][b],cb);
    }
}
struct Action {Row row; int count,shift; long mult;};
using Moves=vector<Action>;
thread_local unordered_map<U,Moves> action[MAXN+1];
const Moves& moves(Row x){
    auto [it,added]=action[x.r].try_emplace(x.a);
    auto &out=it->second;
    if(added) visit(x,{}, {},1,[&](Row y,Row z,long w){
        int j=z.r,e=0;
        while(z.r){int d=z.pop();y.add(d+1);e+=n-2-d;}
        out.push_back({y,j,e,(j%2?-w:w)});
    });
    return out;
}
void add(Z& dst, const Z& val,long w,int shift,int digits){
    if(!w||val==0) return;
    assert(shift>=0);
    if(shift==0){
        if(w>0) mpz_addmul_ui(dst.get_mpz_t(),val.get_mpz_t(),w);
        else mpz_submul_ui(dst.get_mpz_t(),val.get_mpz_t(),-w);
        return;
    }
    static thread_local Z tmp;
    mpz_mul_2exp(tmp.get_mpz_t(),val.get_mpz_t(),shift*digits*8);
    if(w==1) dst+=tmp;
    else if(w==-1) dst-=tmp;
    else add(dst,tmp,w,0,digits);
}
// Move signed base 256^a digits into base 256^b.
Z wider(const Z& val,int a,int b){
    if(a==b||val==0) return val;
    assert(b>a);
    int len=(mpz_sizeinbase(val.get_mpz_t(),2)+8*a-1)/(8*a)+1;
    vector<unsigned char> x(a*len),y(b*len,0);
    size_t cnt=0;
    mpz_export(x.data(),&cnt,-1,1,0,0,val.get_mpz_t());
    // Unsigned base expansion. Add the carry from the preceding
    // position for deciding the sign, then compensate it in the
    // *wider* base at exactly the same digit.
    int carry=0;
    for(int i=0;i<len;i++){
        const auto* d=x.data()+i*a;
        auto* dest=y.data()+i*b;
        memcpy(dest,d,a);
        bool negative=d[a-1]>=128;
        if(!negative && carry && d[a-1]==127){
            negative=true;
            for(int j=a-2;j>=0;j--) if(d[j]!=255){negative=false;break;}
        }
        if(negative) memset(dest+a,255,b-a);
        carry=negative;
    }
    assert(!carry);
    Z z;
    mpz_import(z.get_mpz_t(),y.size(),-1,1,0,0,y.data());
    if(val<0) z=-z;
    return z;
}
using Map=unordered_map<U,Z>;
Map finiteH[2][MAXN+1], block[MAXN+1][MAXN+1];
int pass;
const Z& lookup(Row y,Row r){
    if(!y.r) return finiteH[pass][r.r].at(r.a);
    return block[y.r][r.r].at((y.a<<(4*r.r))|r.a);
}
Z row_sum(Row y,Row r){
    int m=y.r+r.r;
    Z tmp;
    int d=y.pop();
    for(const auto& ar:moves(r))
        add(tmp,lookup(y,ar.row),ar.mult,ar.shift+gain(d,ar.count),width[m]);
    return wider(tmp,width[m],width[m+1]);
}
// For a fixed pair of sizes |y|, |r|, eliminate x, then y.
// The innermost stage has already been tabulated in block.
struct Eliminate {
    Map memo[MAXN+1];
    const Z& eval(Row x,Row y,Row r){
        if(!x.r) return lookup(y,r);
        int m=x.r+y.r+r.r;
        U key=(x.a<<(4*(y.r+r.r)))|(y.a<<(4*r.r))|r.a;
        auto [it,added]=memo[x.r].try_emplace(key);
        Z& ans=it->second;
        if(added){
            int d=x.pop();
            Z tmp;
            for(const auto& ay:moves(y)) for(const auto& ar:moves(r))
                add(tmp,eval(x,ay.row,ar.row),ay.mult*ar.mult,
                    ay.shift+ar.shift+gain(d,ay.count+ar.count),width[m]);
            ans=wider(tmp,width[m],width[m+1]);
        }
        return ans;
    }
};
using Hist=array<int,11>;
// The marked centres are {0} for B and {0,2} for A.
// The next two vertices are the respective missing neighbours.
struct Source {Row x,y,r; int shift; long w;};
using Inputs=array<vector<Source>,MAXN+1>;
Inputs start(bool adjacent){
    map<Hist,long> states;
    Hist init{};
    init[0]=adjacent?2:1;
    init[1]=adjacent?0:1;
    states[init]=pass?-1:1;
    if(pass){init[0]++;init[1]++;states[init]=1;}
    int centers=adjacent?1:2;
    for(int v=0;v<n-centers;v++){
        map<Hist,long> nxt;
        for(auto &kv:states){
            for(int cls=0;cls<3;cls++){
                if(!pass && cls==1) continue;
                for(int mask=0;mask<(1<<centers);mask++){
                    Hist h=kv.first;
                    bool ok=true;
                    int d=(v<2);
                    long w=kv.second;
                    for(int a=0;a<centers;a++) if(mask>>a&1){
                        if((pass?a:0)==cls || (v<2&&(adjacent || a==v))){ok=false;break;}
                        ++h[a];++d;w=-w;
                    }
                    if(ok){assert(d<=2); ++h[2+3*cls+d];nxt[h]+=w;}
                }
            }
        }
        states.swap(nxt);
    }
    Inputs all;
    int subtract=adjacent?4*(n-2)-1:4*(n-2);
    for(auto &kv:states){
        const auto& h=kv.first;
        Row rows[3];
        int shift=gain(0,h[0])+gain(0,h[1])-subtract;
        for(int j=0;j<3;j++) for(int d=0;d<3;d++){
            int count=h[2+j*3+d];
            rows[j].put(d,count);shift+=count*gain(0,d);
        }
        if(rows[0].r>rows[1].r) swap(rows[0],rows[1]);
        all[rows[2].r].push_back({rows[0],rows[1],rows[2],shift,kv.second});
    }
    return all;
}
void output(Z packed,int degree){
    Z base=Z(1)<<(8*width[n]), half=base/2, sum=0;
    cout<<"[";
    for(int i=0;i<=degree;i++){
        Z d=((packed+half)&(base-1))-half;
        packed=(packed-d)>>(8*width[n]);
        sum+=d;
        if(i) cout<<",";
        cout<<d;
    }
    assert(packed==0 && sum==1);
    cout<<"]";
}
struct Work {Row y,r; long w; Z* target; Z value;};
void prepare(Row a,int m,int minD,int r,vector<Work>& work){
    if(a.r==m){
        Z& target=finiteH[pass][m][a.a];
        visit(a,{},{},1,[&](Row free,Row pending,long w){
            if(free.r==r) work.push_back({pending,free,-w,&target,{}});
        });
        return;
    }
    for(int i=minD;i<=n-m;i++){
        auto b=a;b.put(i);prepare(b,m,i,r,work);
    }
}
// Sweep over the number of vertices in the unassigned blocks.
// Every block sum with r free vertices only uses H on r vertices.
void process(Z& a,Z& b){
    int top=n-2;
    auto first=start(false);
    Inputs second;
    if(!pass)second=start(true);
    if(!pass)finiteH[0][0][0]=1;
    else for(int j=0;j<=top;j++)finiteH[1][j]=std::move(finiteH[0][j]);
    for(int r=0;r<=top+!pass;r++){
        for(int m=r+1;m<=top+!pass;m++){
            vector<Work> work;
            prepare({},m,0,r,work);
            auto& tbl=block[m-r][r];
            tbl.reserve(work.size());
            #pragma omp parallel for schedule(dynamic,32) if (work.size()>80)
            for(size_t i=0;i<work.size();i++)
                work[i].value=row_sum(work[i].y,work[i].r);
            for(auto& item:work){
                add(*item.target,item.value,item.w,0,width[m+1]);
                U key=(item.y.a<<(4*r))|item.r.a;
                tbl.emplace(key,std::move(item.value));
            }
        }
        vector<Z> results(n+1);
        #pragma omp parallel for schedule(dynamic,1) if (pass)
        for(int len=0;len<=n;len++){
            Eliminate cache;
            for(auto& st:first[r]) if(st.y.r==len)
                add(results[len],cache.eval(st.x,st.y,st.r),st.w,st.shift,width[n]);
        }
        for(auto& value:results) a+=value;
        for(auto& st:second[r]) add(b,lookup(st.y,st.r),st.w,st.shift,width[n]);
        for(int t=0;t<=n;t++) Map().swap(block[t][r]);
        cerr<<"pass="<<pass<<" r="<<r<<" "<<float(clock())/CLOCKS_PER_SEC<<" cpu seconds"<<endl;
    }
}
int main(int argc,char** argv){
    if(argc!=2) return 1;
    n=stoi(argv[1]);
    if(n<4 || n>MAXN) return 1;
    static_assert(sizeof(long)>=8);
    Z fact[MAXN+1]={1};
    for(int j=1;j<=n;j++){
        binom[j][0]=binom[j][j]=1;
        for(int k=1;k<j;k++) binom[j][k]=binom[j-1][k]+binom[j-1][k-1];
        fact[j]=(j+1)*fact[j-1];
        // At most (j+1)! 2^j ordered-block terms, 2^C(j,2) choices.
        Z norm=fact[j]<<(j+C(j));
        width[j]=(mpz_sizeinbase(norm.get_mpz_t(),2)+1+7)/8;
    }
    binom[0][0]=1;
    width[n-1]=width[n];
    int u=n*C(n-1)-4*(n-2);
    Z a,b;
    pass=0;
    process(a,b);
    pass=1;
    process(a,b);
    cout<<"[";
    output(a,u);
    cout<<",";
    output(b,u+1);
    cout<<"]\n";
}
