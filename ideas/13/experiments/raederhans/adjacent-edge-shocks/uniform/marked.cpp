// Exact signed partition computation on near-complete graphs. See MARK.md.
#include <algorithm>
#include <array>
#include <cassert>
#include <ctime>
#include <omp.h>
#include <string>
#include <cstdlib>
#ifdef NDEBUG
#error Assertions must be enabled.
#endif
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
constexpr int MAXN=17;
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
        assert((d<16 || (r==0 && d==16)) && r<15);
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
int rankrow(Row x){
    // Encode a nondecreasing sequence by colex rank.
    // With n=17 a single column may reach 16 after the last row.
    // It then goes straight to H[1], without packing another digit.
    if(x.r==1) return int(x.a);
    int rank=0;
    while(x.r){
        int j=x.r, d=x.pop();
        rank+=binom[d+j-1][j];
    }
    return rank;
}
struct Action {int idx,count,shift; long mult;};
using Moves=vector<Action>;
thread_local unordered_map<U,Moves> action[MAXN+1];
const Moves& moves(Row x){
    auto [it,added]=action[x.r].try_emplace(x.a);
    auto &out=it->second;
    if(added) visit(x,{}, {},1,[&](Row y,Row z,long w){
        int j=z.r,e=0;
        while(z.r){int d=z.pop();y.add(d+1);e+=n-2-d;}
        out.push_back({rankrow(y),j,e,(j%2?-w:w)});
    });
    return out;
}
void add(Z& dst, const Z& val,long w,int shift,int digits){
    if(!w||val==0) return;
    assert(shift>=0);
    if(shift==0){
        if(w==1){dst+=val;return;}
        if(w==-1){dst-=val;return;}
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
// At a pending block Y, x is ordinary, o allows a single half edge in Y,
// d marks one omitted edge anywhere in the remaining graph.
struct Val{ Z x,o,d; };
using Vec=vector<Val>;
Vec H[MAXN];
int r;
vector<Moves> acts;
array<omp_lock_t,4096> locks;
Z A,B;
int bin(int i,int j){return i>=0&&j>=0&&i>=j?binom[i][j]:0;}
void emit(int y,int inY,int inR,const Val& v,Z& a,Z& b){
    if(inY>2)return;
    int k=inY+inR;
    int shift=gain(0,k)+k*(n-2);
    for(int g=1;g<=2;g++){
        long w=long(bin(g,inY))*bin(n-1-g,k-g)*bin(n-1-k,y-inY);
        if(!w)continue;
        if((k-g)%2)w=-w;
        if(g==1)add(a,v.d,w,shift,width[n]);
        else add(b,v.x,w,shift,width[n]);
    }
}
struct Hist{
    int c[MAXN]={};
    int len=0;
};
struct RInfo{
    int count[MAXN]={};
};
vector<RInfo> rs;
void contribute(const Hist& y,int i,const Val& v,Z& a,Z& b){
    const int m=r+y.len,limit=n-m;
    const auto& q=rs[i];
    long w=-1;
    int rank=0,k=0;
    for(int j=0;j<=limit;j++){
        int old=k,c=q.count[j]+y.c[j];
        w*=binom[c][y.c[j]];
        k+=c;
        if(j>0 && c>0)rank+=binom[j+k][j]-binom[j+old][j];
    }
    assert(k==m && rank<int(H[m].size()));
    if(m==n-1) emit(y.len,y.c[1],q.count[1],v,a,b);
    auto& val=H[m][rank];
    if(omp_in_parallel())omp_set_lock(&locks[rank&4095]);
    add(val.x,v.x,w,0,width[m+1]);
    add(val.d,v.d,w,0,width[m+1]);
    if(omp_in_parallel())omp_unset_lock(&locks[rank&4095]);
}
// A block of size y.len is built by appending the greatest defect.
// The only child table it needs has the previous defect multiset.
void extend(const Vec& prev,const Hist& before,int d,Vec& data,Z& a,Z& b){
    Hist y=before;
    ++y.c[d];++y.len;
    const int m=y.len+r,lim=n-m,base=width[m],wb=base*8;
    const int cnt=binom[n-y.len][r];
    const bool need_o=d<lim;
    data.resize(cnt);
    int g[MAXN],s[MAXN];
    for(int k=0;k<=r;k++){g[k]=gain(d,k);s[k]=n-2-d-k;}
    Z xx,oo,dd,prod,prod2,shifted,shiftd;
    for(int i=0;i<cnt;i++){
        xx=0;oo=0;dd=0;
        for(const auto& f:acts[i]){
            const int k=f.count;
            const int sh=(f.shift+g[k])*wb;
            const auto& u=prev[f.idx];
            long w=f.mult;
            long aw=abs(w);
            if(aw==1){
                mpz_mul_2exp(shifted.get_mpz_t(),u.x.get_mpz_t(),sh);
                mpz_mul_2exp(shiftd.get_mpz_t(),u.d.get_mpz_t(),sh);
            }else{
                mpz_mul_ui(prod.get_mpz_t(),u.x.get_mpz_t(),aw);
                mpz_mul_ui(prod2.get_mpz_t(),u.d.get_mpz_t(),aw);
                mpz_mul_2exp(shifted.get_mpz_t(),prod.get_mpz_t(),sh);
                mpz_mul_2exp(shiftd.get_mpz_t(),prod2.get_mpz_t(),sh);
            }
            if(w>0){xx+=shifted;dd+=shiftd;}else{xx-=shifted;dd-=shiftd;}
            if(k)add(dd,shifted,w>0?-k:k,0,base);
            if(need_o)add(oo,shifted,w>0?1:-1,s[k],base);
            if(before.len){
                if(need_o)add(oo,u.o,w,f.shift+g[k],base);
                add(dd,u.o,w,f.shift+g[k]+s[k],base);
            }
        }
        auto& v=data[i];
        v.x=wider(xx,base,width[m+1]);
        v.d=wider(dd,base,width[m+1]);
        contribute(y,i,v,a,b);
        if(need_o)v.o=wider(oo,base,width[m+1]);
    }
}
void branch(const Vec& prev,Hist y,int d,Z& a,Z& b){
    Vec data;
    extend(prev,y,d,data,a,b);
    ++y.c[d];++y.len;
    for(int e=d;e<=n-r-y.len-1 && r+y.len<n-1;e++)
        branch(data,y,e,a,b);
}
void run(int rr){
    r=rr;
    if(r==1){
        for(const auto& v:H[1]) assert(v.x==-1 && v.d==0 && v.o==0);
    }
    if(r==n-1){
        for(int i=0;i<=r;i++) emit(0,0,i,H[r][i],A,B);
        return;
    }
    int cnt=binom[n-1][r];
    rs.clear(); rs.resize(cnt);
    acts.clear();acts.resize(cnt);
    auto initrow=[&](auto& self,Row x,int d)->void{
        if(x.r==r){
            int i=rankrow(x);
            acts[i]=moves(x);
            while(x.r)rs[i].count[x.pop()]++;
            return;
        }
        for(int j=d;j<=n-1-r;j++){auto z=x;z.put(j);self(self,z,j);}
    };
    initrow(initrow,{},0);
    action[r].clear();
    vector<Vec> level(n-r);
    for(int i=0;i<n-r;i++)extend(H[r],{},i,level[i],A,B);
    if(r<=n-3){
        vector<pair<int,int>> jobs;
        for(int j=0;j<=n-r-2;j++)for(int i=0;i<=j;i++)jobs.emplace_back(i,j);
        #pragma omp parallel
        {
            Z a,b;
            #pragma omp for schedule(dynamic,1)
            for(int z=0;z<int(jobs.size());z++){
                auto [i,j]=jobs[z];Hist y;++y.c[i];y.len=1;
                branch(level[i],y,j,a,b);
            }
            #pragma omp critical
            {A+=a; B+=b;}
        }
    }
    Vec().swap(H[r]);
}
void output(Z packed,int degree,int off,int div){
    Z base=Z(1)<<(8*width[n]),half=base/2,sum=0;
    cout<<"[";
    for(int i=-off;i<=degree;i++){
        Z d=((packed+half)&(base-1))-half;
        packed=(packed-d)>>(8*width[n]);
        assert(mpz_divisible_ui_p(d.get_mpz_t(),div));
        d/=div;
        if(i<0){assert(d==0); continue;}
        sum+=d;
        if(i)cout<<",";
        cout<<d;
    }
    assert(packed==0 && sum==1);
    cout<<"]";
}
int main(int argc,char** argv){
    if(argc!=2) return 1;
    n=stoi(argv[1]);
    if(n<4 || n>MAXN) return 1;
    static_assert(sizeof(long)>=8);
    Z f=1;
    binom[0][0]=1;
    for(int j=1;j<=n;j++){
        binom[j][0]=binom[j][j]=1;
        for(int k=1;k<j;k++)binom[j][k]=binom[j-1][k]+binom[j-1][k-1];
        f*=j;
        Z norm=f*(j+1)*(j+1);norm<<=j+C(j);
        width[j]=(mpz_sizeinbase(norm.get_mpz_t(),2)+1+7)/8;
    }
    width[n-1]=width[n];
    for(auto& l:locks)omp_init_lock(&l);
    for(int m=0;m<n;m++)H[m].resize(binom[n][m]);
    H[0][0].x=1;
    double t0=omp_get_wtime();
    for(int j=0;j<n;j++){
        run(j);
        cerr<<n<<" r="<<j<<" wall "<<omp_get_wtime()-t0<<" cpu "<<double(clock())/CLOCKS_PER_SEC<<endl;
    }
    int N=n*C(n-1),s=4*(n-2);
    cout<<"[";output(A-(n-2)*B,N-s,s,C(n-2));cout<<",";
    output(B,N-s+1,s-1,1);cout<<"]\n";
}
