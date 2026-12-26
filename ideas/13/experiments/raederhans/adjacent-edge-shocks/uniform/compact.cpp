// Interval certificate for 10 <= n p^(2n-4) <= 4 log n. See CUTS.md.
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
// The odd log series through degree 13 tail is harmless even after multiplying
// by 4*(1+floor(log_2(n))). Use a rational 1/1000 allowance.
constexpr int top=3500;
B cap(B p,B z,int n){return 1-z+(n-2)*(1-p)*z*z/(2*p*(1-z));}
// beta(z) is decreasing for z <= 2/3. Bound it at n*z=10.
void tailcheck(int n){
    I l=0,u=S;
    while(l+1<u){
        I k=(l+u)/2;
        B v=n*power(B(k,k),2*n-4);
        if(v.b<10*S) l=k; else u=k;
    }
    B p(l,l), b=cap(p,B(10)/n,n);
    assert(p.a>0 && b.b<S);
    for(int i=2;i<n/3;i++)
        assert(100*(n-i)*W(power(b,n-2*i-1).b) < 17*W(i-1)*S);
    int m=2*n*n/9-2*n+4;
    I prod=S;
    int shift=n;
    for(int i=0;i<m;i++){
        prod=up(prod,b.b);
        while(prod<S && shift>0){prod*=2; --shift;}
        if(shift==0 && prod<S/1000)break;
    }
    assert(shift==0 && prod<S/1000);
}
// Upper bound for beta^(2n-8) / f_(n-3), with a floating exponent
// and integer significand. For n>300 Harris gives a direct denominator.
I cutratio(int n,B b,const B *r,B p,B z){
    if(n>300) {
        B base=(b*b)/(1-z/(p*p));
        if(base.b>S)return S;
        return (power(base,n-4)/(1-z/(p*p))).b;
    }
    I value=S,c=up(b.b,b.b);
    int e=0;
    for(int j=1;j<=n-3;j++){
        value=over(j==1?value:up(value,c),r[j].a);
        while(value>=2*S){value=(value+1)/2;++e;}
        while(value<S){value*=2;--e;}
    }
    if(e>=0)return S;
    while(e<0){value=(value+1)/2;++e;}
    return value;
}
bool cuts(int n,B p,B q,B z,const B *r,I gap){
    B b=cap(p,z,n);
    if(b.b>=S) return false;
    I val=cutratio(n,b,r,p,z);
    if(val>S/n)return false;
    B base(val,val);
    B J2=base*(B(121)/100),J1=J2*(n-1);
    B JT=base*(n-1)*(z/power(p,8)+B(21)/100);
    B h=q/p,g=1/p;
    B z2=z*z,m=h*(2*n-4);
    B one=2*z*((2*h+4*h*h)*J1+(n-2)*h*h*JT);
    B pos=z2*(g+g*g*g*(h*(n-3))*(h*(n+1))+8*h*g)*(J1+3*J2);
    B neg=z2*(2*h*(n-2)*g*g+g*g*g*(12*h*n-40*h)*h)*(JT+J2);
    B other=z2*(1+4*m*g+2*m*m*g*g)*(6*J2);
    return (one+pos+neg+other).b<gap;
}
// A positive recurrence for ratios, with at most L products per row.
bool check(int n,B x,B threshold){
    const int m=n-1;
    B q=x/n,p=1-q,h=power(p,n-2),z=h*h;
    if((n*z).b<10*S || (n*z).a>threshold.b) return true;
    if(x.b-x.a>S/100) return false;
    constexpr int ring=64;
    B r[301],v[301],hp=h;
    // If n>300, start 63 rows from the end. The prehistory uses
    // 0<=v_i<=.52 and 1-h*p^(d-1)<=r_d<2.
    const int skip=(n>300?n-ring:0);
    int end=m-skip;
    if(skip) {
        hp=h*power(p,skip);
    }
    r[1]=1-hp;
    if(skip)r[1].b=2*S;
    for(int d=1;d<end;d++){
        assert(r[d].a>0);
        v[d]=(d+skip)*q*hp/r[d];
        v[d].b=min(v[d].b,over(52,100));
        assert(0<=v[d].a && v[d].a<=v[d].b);
        hp=hp*p;
        I a=S,b=S,lo=S-hp.b,hi=S-hp.a;
        for(int j=1;j<=min(d+skip,L);j++){
            a=down(a,(d>=j? v[d-j+1].a:0))/j;
            b=(up(b,(d>=j? v[d-j+1].b:over(52,100)))+j-1)/j;
            lo+=a;hi+=b;
        }
        // The omitted sum is below 2*(.52)^14/14! < 2^-48.
        r[d+1]={lo,hi+(d+skip>L?1:0)};
    }
    B t=q/p,c1=t*z,c2=c1*c1/p,c3=c2*c1/(p*p),c4=c3*c1/(p*p*p);
    B old=r[end-1];
    B diff=r[end]-old;
    // Subtract consecutive ratio recurrences before enclosing.
    B alt=q*z/p;
    B term=1;
    for(int j=1;j<=L;j++){
        term=term/j;
        alt=alt+term*(v[end-1]-v[end-1-j]);
        term=term*v[end-1-j];
    }
    diff={max(diff.a,alt.a-1),min(diff.b,alt.b+1)};
    B delta=(old-1)*(old-1)+old*diff
            -(4+(n-3)*t)*c1*old+6*c1/p+(6-(n-3)*(1-2*t))*c2
            +(((n-3)*(2-t)-4)*c3-4*c2/(p*p))/r[end-2]
            -(n-4)*c4/(r[end-2]*r[end-3]);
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
    int lo=17,hi=top;
    if(argc==3){lo=atoi(argv[1]);hi=atoi(argv[2]);}
    assert(lo>=17 && lo<=hi && hi<=top);
    int total=0;
    #pragma omp parallel for schedule(dynamic,1) reduction(+:total)
    for(int n=lo;n<=hi;n++){
        tailcheck(n);
        int count=certify(n,{S/20,3*S},threshold(n)+B(1)/1000);
        total+=count;
        #pragma omp critical
        if(n%100==0 || n==lo || n==hi) cerr<<n<<" "<<count<<endl;
    }
    cout<<"orders "<<lo<<".."<<hi<<" passed on "<<total<<" intervals"<<endl;
}
