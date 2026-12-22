// Interval proof for 17 <= n < 500. See DENSE.md.
// Each endpoint is an integer multiple of 2^-48. C++20 and 128-bit integers.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <array>
#include <cstdlib>
#ifdef NDEBUG
#error Assertions must be enabled.
#endif
using namespace std;
using I = int64_t;
using W = __int128;
constexpr int bits=48, L=13;
constexpr I S=I(1)<<bits;
constexpr I unit(I x){return x*S;}
I small(W x){
    assert(-W(16000)*S<x && x<W(16000)*S);
    return I(x);
}
I down(I a,I b){return small((W(a)*b)>>bits);}
I up(I a,I b){return -down(-a,b);}
I under(I a,I b){
    assert(b>0);
    return small((W(a)*S-(a<0?b-1:0))/b);
}
I over(I a,I b){return -under(-a,b);}
struct B {
    I a,b;
    B(I a,I b):a(a),b(b){assert(a<=b);}
    B(int x=0):a(unit(x)),b(unit(x)){}
};
B operator+(B x,B y){return {x.a+y.a,x.b+y.b};}
B operator-(B x,B y){return {x.a-y.b,x.b-y.a};}
B operator*(B x,B y){
    if(x.a>=0 && y.a>=0)return {down(x.a,y.a),up(x.b,y.b)};
    return {min({down(x.a,y.a),down(x.a,y.b),down(x.b,y.a),down(x.b,y.b)}),
            max({up(x.a,y.a),up(x.a,y.b),up(x.b,y.a),up(x.b,y.b)})};
}
B operator/(B x,B y){
    assert(y.a>0);
    return x*B(under(S,y.b),over(S,y.a));
}
B power(B x,int k){
    B ans=1;
    while(k){
        if(k&1) ans=ans*x;
        k/=2;
        if(k) x=x*x;
    }
    return ans;
}
// log n >= k log 2 + 2 sum r^j/j, r=(n-2^k)/(n+2^k).
B log_series(B r){
    B term=r,val=0;
    for(int j=1;j<=13;j+=2){
        val=val+term/j;
        term=term*r*r;
    }
    return 2*val;
}
B threshold(int n){
    int k=0,h=1;
    while(2*h<=n){h*=2;k++;}
    return 4*(k*log_series(B(1)/3)+log_series(B(n-h)/(n+h)));
}
// Bound 2U/f_(n-3) from above. Keep a separate binary exponent so
// that a very small positive quantity never gets rounded to zero.
bool cuts(int n,B p,B q,B z,const B *r,I gap){
    B cap=1-z+((n-2)*q*z*z)/(2*p*(1-z));
    if(cap.b>=S) return false;
    B b(cap.b,cap.b);
    I remain=S-n*power(b,n/2-2).b;
    if(remain<=0) return false;
    I c=up(b.b,b.b), value=S;
    int e=0;
    for(int j=1;j<=n-3;j++){
        value=over(up(value,c),r[j].a);
        while(value>=2*S){value=(value+1)/2;++e;}
        while(value<S){value*=2;--e;}
    }
    // n(n-1)*value*2^e/S < remain*gap/S^2.
    W left=W(n)*(n-1)*value*S, right=W(remain)*gap;
    assert(left>0 && right>0);
    while(e<0 && left>=right){left=(left+1)/2; ++e;}
    return e<=0 && left<right;
}
// A positive recurrence for ratios, with at most L products per row.
bool check(int n,B x,B threshold){
    const int m=n-1;
    B q=x/n,p=1-q,h=power(p,n-2),z=h*h;
    if((n*z).b<threshold.a) return true;
    if(x.b-x.a>S/100) return false;
    B r[501],v[501],hp=h;
    r[1]=1-h;
    for(int d=1;d<m;d++){
        assert(r[d].a>0);
        v[d]=d*q*hp/r[d];
        v[d].b=min(v[d].b,over(52,100));
        assert(0<=v[d].a && v[d].a<=v[d].b);
        hp=hp*p;
        I a=S,b=S,lo=S-hp.b,hi=S-hp.a;
        for(int j=1;j<=min(d,L);j++){
            a=down(a,v[d-j+1].a)/j;
            b=(up(b,v[d-j+1].b)+j-1)/j;
            lo+=a;hi+=b;
        }
        // The omitted sum is below 2*(.52)^14/14! < 2^-48.
        r[d+1]={lo,hi+(d>L?1:0)};
    }
    B t=q/p,c1=t*z,c2=c1*c1/p,c3=c2*c1/(p*p),c4=c3*c1/(p*p*p);
    B old=r[m-1];
    B diff=r[m]-old;
    // Subtract consecutive ratio recurrences before enclosing.
    B alt=q*z/p;
    B term=1;
    for(int j=1;j<=L;j++){
        term=term/j;
        alt=alt+term*(v[m-1]-v[m-1-j]);
        term=term*v[m-1-j];
    }
    diff={max(diff.a,alt.a-1),min(diff.b,alt.b+1)};
    B delta=(old-1)*(old-1)+old*diff
            -(4+(n-3)*t)*c1*old+6*c1/p+(6-(n-3)*(1-2*t))*c2
            +(((n-3)*(2-t)-4)*c3-4*c2/(p*p))/r[m-2]
            -(n-4)*c4/(r[m-2]*r[m-3]);
    return delta.a>0 && cuts(n,p,q,z,r,delta.a);
}
int certify(int n,B x,B thresh){
    if(check(n,x,thresh)) return 1;
    I k=(x.a+x.b)/2;
    if(k<=x.a || k>=x.b){
        cerr<<"unresolved "<<n<<" "<<x.a<<" "<<x.b<<endl;
        abort();
    }
    return certify(n,{x.a,k},thresh)+certify(n,{k,x.b},thresh);
}
int main(int argc,char **argv){
    int lo=17,hi=499;
    if(argc==3){lo=atoi(argv[1]);hi=atoi(argv[2]);}
    assert(lo>=17 && lo<=hi && hi<=499);
    int total=0;
    #pragma omp parallel for schedule(dynamic,1) reduction(+:total)
    for(int n=lo;n<=hi;n++){
        int count=certify(n,{S/20,2*S},threshold(n));
        total+=count;
        #pragma omp critical
        if(n%25==0 || n==lo || n==hi) cerr<<n<<" "<<count<<endl;
    }
    cout<<"orders "<<lo<<".."<<hi<<" passed on "<<total<<" intervals"<<endl;
}
