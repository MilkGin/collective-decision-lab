// Supplement to types.cpp. Exact verification with no degree bound for up to four types.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>

namespace {
using Int = std::int64_t;
constexpr int K=4, D=17, limit=64;
constexpr Int P=Int{1}<<23, denom=10000000, sigma=1675595;
constexpr Int gap=1450000, charge=(sigma*(D-3)-gap)/(D+1);
using Messages = std::array<std::array<Int,K>,K>;
struct Pair {int i, j;};
int k, n[K][K], degree[K], high[K], totals[K], weights[K];
bool external;
Pair tree[K-1], extra[K*(K-1)/2];
int extras;
Int trees, histogram[limit+1];

[[noreturn]] void fail() {
    std::cerr << "Uncertified matrix or arithmetic check failure\n";
    for (int i=0; i<k; ++i) {
        std::cerr << "w=" << weights[i] << " hi=" << high[i];
        for (int j=0; j<k; ++j) std::cerr << " " << n[i][j];
        std::cerr << "\n";
    }
    std::exit(1);
}

void check(Int needed) {
    Messages z{};
    for (int i=0; i<k; ++i) z[i].fill(P/2+(P >> degree[i]));
    for (int step=1; step<=limit; ++step) {
        Int fail_mass=0, prod[K];
        for (int i=0; i<k; ++i) {
            Int t=P>>high[i];
            for (int j=0; j<k; ++j)
                for (int r=0; r<n[i][j]; ++r) t=t*z[j][i]/P;
            prod[i]=t;
            fail_mass+=weights[i]*t;
        }
        if (denom*fail_mass>needed) {
            ++histogram[step];
            return;
        }
        Messages next{};
        for (int i=0; i<k; ++i) for (int j=0; j<k; ++j) if (n[i][j]) {
            if (z[j][i]<P/2 || z[j][i]>P) fail();
            next[i][j]=P/2+(prod[i]*P)/(2*z[j][i]);
        }
        z=next;
    }
    fail();
}

// Least allowed degree at i, given the previous sorted degree.
int minimum(int i, int lower) {
    if (!external && i==k-1) lower=std::max(lower,9);
    return std::max(lower,totals[i]);
}

// Optimistic surplus for the remaining rows, ignoring all external charges.
// The bound decreases with degree for d>=2.
Int upper(int i, int lower) {
    Int bound=0;
    for (; i<k; ++i) {
        if (i>=K) fail();
        lower=minimum(i,lower);
        bound+=weights[i]*(P*(gap-sigma*(lower-4))-denom*(P>>lower));
    }
    return bound;
}

void diagonals(int i, int lower, Int budget, Int f0, bool has_stub) {
    if (i==k) {
        if (!external || has_stub) check(budget);
        return;
    }
    if (i>=K) fail();
    for (int d=minimum(i,lower); d<=D; ++d) {
        degree[i]=d;
        Int b=budget+P*weights[i]*(gap-sigma*(d-4));
        Int f=f0+weights[i]*denom*(P>>d);
        Int tail=upper(i+1,d);
        if (b-f+tail<0) break;
        int hmax=external ? d-totals[i] : 0;
        for (int h=0; h<=hmax; ++h) {
            Int remainder=b-P*weights[i]*charge*h;
            if (remainder-f+tail<0) break;
            high[i]=h;
            n[i][i]=d-totals[i]-h;
            diagonals(i+1,d,remainder,f,has_stub || h>0);
        }
    }
}

// Non-tree edge multiplicities are forced up to an integral multiplier.
void chords(int t) {
    if (upper(0,2)<0) return;
    if (t==extras) {
        diagonals(0,2,0,0,false);
        return;
    }
    auto [i,j]=extra[t];
    int g=std::gcd(weights[i],weights[j]);
    int a=weights[j]/g, b=weights[i]/g;
    int r=std::min((D-totals[i])/a,(D-totals[j])/b);
    for (int q=0; q<=r; ++q) {
        n[i][j]=q*a; n[j][i]=q*b;
        totals[i]+=q*a; totals[j]+=q*b;
        chords(t+1);
        totals[i]-=q*a; totals[j]-=q*b;
    }
}

void assign(int t) {
    if (t==k-1) {
        ++trees;
        for (int i=0; i<k; ++i) if (weights[i]<1 || weights[i]>4913) fail();
        chords(0);
        return;
    }
    if (t>=K-1) fail();
    auto [i,j]=tree[t];
    for (int a=1; a<=D-totals[i]; ++a) for (int b=1; b<=D-totals[j]; ++b) {
        n[i][j]=a; n[j][i]=b;
        totals[i]+=a; totals[j]+=b;
        int w=weights[i]*a;
        for (int p=0; p<k; ++p) weights[p]*=b;
        weights[j]=w;
        assign(t+1);
        weights[j]=0;
        for (int p=0; p<k; ++p) weights[p]/=b;
        totals[i]-=a; totals[j]-=b;
    }
}

// Select all labelled spanning trees, allowing duplicates in completed tables.
void select(int mask) {
    bool edge[K][K]{}, seen[K]{};
    int bit=0, size=0;
    extras=0;
    for (int i=0; i<k; ++i) for (int j=0; j<i; ++j) {
        if ((mask>>bit++)&1) {
            edge[i][j]=edge[j][i]=true;
            ++size;
        } else extra[extras++]={i,j};
    }
    if (size!=k-1) return;
    seen[0]=true;
    for (int t=0; t<k-1; ++t) {
        int u=-1, v=-1;
        for (int i=0; i<k; ++i) if (seen[i])
            for (int j=0; j<k; ++j) if (!seen[j] && edge[i][j]) {
                u=i;
                v=j;
            }
        if (u<0) return;
        tree[t]={u,v};
        seen[v]=true;
    }
    weights[0]=1;
    assign(0);
}
}

int main() {
    for (bool mode: {true,false}) {
        external=mode;
        for (k=1; k<=K-int(mode); ++k) {
            trees=0;
            std::fill(histogram,histogram+limit+1,0);
            for (int mask=0; mask<(1<<(k*(k-1)/2)); ++mask) select(mask);
            std::cout << (external ? "stub " : "mid ") << "k=" << k << " trees=" << trees;
            Int count=0;
            for (int i=1; i<=limit; ++i) if (histogram[i]) {
                count+=histogram[i];
                std::cout << " " << i << ":" << histogram[i];
            }
            constexpr Int expected_trees[]={1,289,117912,77507488};
            constexpr Int expected_mid[]={0,144,48959,26087831};
            constexpr Int expected_stub[]={2,462,264658,0};
            if (trees!=expected_trees[k-1] ||
                count!=(external ? expected_stub : expected_mid)[k-1]) fail();
            std::cout << " trials=" << count << std::endl;
        }
    }
}
