// Exact finite certificate for four types of degree at most eight and five of degree at most six.
// Build with any C++17 compiler. No floating-point arithmetic or external data.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>

namespace {
using Int = std::int64_t;
constexpr int K = 5, limit = 64;
constexpr Int P = Int{1} << 26;
constexpr Int denom = 10000000, sigma = 1675595;
using Matrix = std::array<std::array<int, K>, K>;
using Messages = std::array<std::array<Int, K>, K>;

int k, D, support[K][K], degree[K], totals[K], weights[K];
Matrix n;
Int balanced, exempt, histogram[limit+1];

void fail() {
    std::cerr << "Uncertified matrix or arithmetic check failure\n";
    for (int i=0; i<k; ++i) {
        std::cerr << "w=" << weights[i];
        for (int j=0; j<k; ++j) std::cerr << " " << n[i][j];
        std::cerr << "\n";
    }
    std::exit(1);
}

// Starting at type zero, extend integral weights along a spanning tree.
// Each extension multiplies existing weights by at most D.
bool balance() {
    std::fill(weights, weights+k, 0);
    weights[0]=1;
    for (int step=1; step<k; ++step) {
        int u=-1, v=-1;
        for (int i=0; i<k; ++i) if (weights[i])
            for (int j=0; j<k; ++j) if (!weights[j] && n[i][j]) {
                u=i;
                v=j;
            }
        if (u<0) return false;
        int w=weights[u]*n[u][v];
        for (int i=0; i<k; ++i) weights[i]*=n[v][u];
        weights[v]=w;
    }
    for (int i=0; i<k; ++i) {
        if (weights[i]<1 || weights[i]>1296) fail();
        for (int j=0; j<i; ++j)
            if (weights[i]*n[i][j]!=weights[j]*n[j][i]) return false;
    }
    return true;
}

// The five-type witness, ordered L,A,Q,D,E. Only degrees of L,A coincide.
bool witness() {
    const Matrix pattern{{
        {0,0,0,1,2},
        {0,0,0,0,3},
        {0,0,3,1,0},
        {3,0,2,0,0},
        {1,5,0,0,0}
    }};
    for (int flip=0; flip<2; ++flip) {
        const int order[]={flip,1-flip,2,3,4};
        bool ok=true;
        for (int i=0; i<K; ++i) for (int j=0; j<K; ++j)
            if (n[order[i]][order[j]] != pattern[i][j]) ok=false;
        if (ok) return true;
    }
    return false;
}

void check() {
    ++balanced;
    Int W=0, sum=0, f0=0;
    bool alt=true;
    for (int i=0; i<k; ++i) {
        W+=weights[i];
        sum+=weights[i]*degree[i];
        f0+=weights[i]*(P >> degree[i]);
        if (degree[i]!=3 && degree[i]!=6) alt=false;
        for (int j=0; j<k; ++j)
            if (n[i][j] && degree[i]+degree[j]!=9) alt=false;
    }
    if (k==5 ? witness() : alt) {
        if (sum!=4*W) fail();
        ++exempt;
        return;
    }
    const Int bound=(k==5 ? 8550150 : 8550000);
    const Int needed=P*((denom-bound)*W - sigma*(sum-4*W));
    if (denom*f0>needed) {
        ++histogram[0];
        return;
    }
    // The first round from P/2 is exact at every degree considered.
    Messages z{};
    for (int i=0; i<k; ++i) z[i].fill(P/2+(P >> degree[i]));
    for (int step=1; step<=limit; ++step) {
        Int fail_mass=0;
        Int prod[K];
        for (int i=0; i<k; ++i) {
            Int t=P;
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
            // Rounding prod[i] down before removing a factor is conservative.
            next[i][j]=P/2+(prod[i]*P)/(2*z[j][i]);
        }
        z=next;
    }
    fail();
}

// For fixed off-diagonal counts, vary sorted row sums. Each diagonal
// entry is uniquely determined by its row sum.
void diagonals(int i, int lower) {
    if (i==k) {
        check();
        return;
    }
    if (i>=K) fail();
    for (int d=std::max(lower,totals[i]); d<=D; ++d) {
        degree[i]=d;
        n[i][i]=d-totals[i];
        diagonals(i+1,d);
    }
}

void fill(int i, int j, int used) {
    if (i==k) {
        if (balance()) diagonals(0,1);
        return;
    }
    if (j==k) {
        totals[i]=used;
        fill(i+1,0,0);
        return;
    }
    if (i>=K || j>=K) fail();
    if (support[i][j]) {
        for (int v=1; v<=D-used; ++v) {
            n[i][j]=v;
            fill(i,j+1,used+v);
        }
    } else {
        n[i][j]=0;
        fill(i,j+1,used);
    }
}
}

int main() {
    for (k=1; k<=K; ++k) {
        D=(k==5 ? 6 : 8);
        balanced=exempt=0;
        std::fill(histogram,histogram+limit+1,0);
        for (int mask=0; mask<(1<<(k*(k-1)/2)); ++mask) {
            int bit=0;
            for (int i=0; i<k; ++i) for (int j=0; j<i; ++j)
                support[i][j]=support[j][i]=(mask >> bit++) & 1;
            fill(0,0,0);
        }
        std::cout << "k=" << k << " total=" << balanced << " exempt=" << exempt;
        Int count=exempt;
        for (int i=0; i<=limit; ++i) if (histogram[i]) {
            count+=histogram[i];
            std::cout << " " << i << ":" << histogram[i];
        }
        constexpr Int expected[K]={8,750,94696,17856731,155739706};
        constexpr Int exceptions[K]={0,1,7,63,2};
        if (count!=balanced || count!=expected[k-1] || exempt!=exceptions[k-1]) fail();
        std::cout << std::endl;
    }
}
