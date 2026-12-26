// Independent nine-vertex check from all 9^7 Pruefer words.
// c++ -std=c++17 -O2 nine.cpp -o nine && ./nine
#include <array>
#include <cstdint>
#include <iostream>

namespace {
constexpr int n = 9;
constexpr int length = n - 2;
constexpr int e0 = 3 * 8 * 7 / 2 - 4;
constexpr int shift = length * (length - 1) / 2 + 2 * length - 2;
using I = std::int64_t;
using Counts = std::array<int,n>;
using Edges = std::array<Counts,n>;
constexpr int pairs(int d) { return d * (d - 1) / 2; }

I power(int exp) {
    if (exp < 0 || exp > 34) throw "out-of-range shift";
    return I{1} << exp;
}

void join(Edges &tree, Counts &live, int a, int b) {
    tree[a][b] = tree[b][a] = 1;
    --live[a];
    --live[b];
}

void score(bool b, const Edges &tree, const Counts &deg, I &sum, I &extra) {
    if (tree[0][1] || (b ? tree[0][2] : tree[2][3])) return;
    Counts residual{};
    int silent = 0;
    for (int i=0; i<n; ++i) {
        int host = 8 - (i==0 || i==1) - (b ? (i==0 || i==2) : (i==2 || i==3));
        residual[i] = host - deg[i];
        silent += pairs(host) - pairs(residual[i]);
    }
    const int exponent = shift + e0 - silent;
    sum += power(exponent);
    if (!b) return;
    for (int i=0; i<n; ++i) for (int j=i+1; j<n; ++j) {
        if (tree[i][j] || (i==0 && (j==1 || j==2))) continue;
        extra += power(exponent - (residual[i]-1) - (residual[j]-1));
    }
}
}  // namespace

int main() {
    I wa = 0, wb = 0, jb = 0;
    int words = 1;
    for (int i=0; i<length; ++i) words *= n;
    for (int index=0; index<words; ++index) {
        std::array<int,length> word{};
        Counts deg{};
        deg.fill(1);
        int x = index;
        for (int &letter : word) {
            letter = x % n;
            x /= n;
            ++deg[letter];
        }
        Counts live = deg;
        Edges tree{};
        for (int a : word) {
            int i=0;
            while (live.at(i)!=1) ++i;
            join(tree,live,i,a);
        }
        int first = -1;
        for (int i=0; i<n; ++i) if (live[i]) {
            if (first<0) first=i;
            else join(tree,live,first,i);
        }
        score(false,tree,deg,wa,jb);
        score(true,tree,deg,wb,jb);
    }
    std::cout << words << " words, denominator " << power(shift)
              << ", numerators " << wa << ' ' << wb << ' ' << jb << '\n';
    if (wa != 15566459*power(shift-16) || wb != 16098099*power(shift-16)
        || jb != 1089814569*power(shift-27) || 9*(wb-wa) <= 8*jb) return 1;
    std::cout << "Nine-vertex check passed.\n";
}
