// Exact two-step coverage-gap scan on trees (C++17 accelerator for scan.py).
//
// Input : file of tree parent lists, one per line: n p1 p2 ... p_{n-1}
//         (produced by: python scan.py --dump N > treesN.txt)
// Output: one line per input tree: n gap min_mask max_mask
//         where gap = (max_missed - min_missed) over layouts sharing one summary,
//         scaled by 2^(n-1) (so Delta_N / N = gap / (N * 2^(n-1))).
//
// Compile: clang++ -O3 -std=c++17 scan_fast.cpp -o scan_fast
// Checked against scan.py outputs for n = 12..14 (identical maxima).
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <unordered_map>
#include <vector>
using namespace std;
// Key: sorted triple codes packed 4 x 16 bits per word (n <= 16 -> 4 words).
// code = (seed << 12) | (deg << 6) | j, so 16-bit codes never collide.
struct Key {
    uint64_t w[4];
    bool operator==(const Key& o) const {
        return w[0] == o.w[0] && w[1] == o.w[1] && w[2] == o.w[2] && w[3] == o.w[3];
    }
};
struct H {
    size_t operator()(const Key& k) const {
        auto mix = [](uint64_t z) {
            z += 0x9e3779b97f4a7c15ULL;
            z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
            z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
            return z ^ (z >> 31);
        };
        return mix(k.w[0]) ^ (mix(k.w[1]) * 0x9e3779b97f4a7c15ULL) ^ (mix(k.w[2]) << 1) ^ (mix(k.w[3]) * 3);
    }
};

struct G { long long mn; int amn; long long mx; int amx; };

int main(int argc, char** argv) {
    if (argc < 2) { fprintf(stderr, "usage: %s trees.txt\n", argv[0]); return 1; }
    ifstream in(argv[1]);
    int n;
    while (in >> n) {
        if (n > 16) { fprintf(stderr, "n<=16 supported\n"); return 1; }
        vector<int> par(n); par[0] = -1;
        for (int i = 1; i < n; i++) in >> par[i];
        vector<unsigned> adjm(n, 0);
        vector<int> deg(n, 0);
        for (int i = 1; i < n; i++) {
            adjm[i] |= 1u << par[i]; adjm[par[i]] |= 1u << i;
            deg[i]++; deg[par[i]]++;
        }
        int M = 1 << n;
        unordered_map<Key, G, H> mp;
        mp.reserve(M * 2);
        int bestgap = 0, besta = 0, bestb = 0;
        int j[24];
        unsigned short codes[24];
        for (int mask = 0; mask < M; ++mask) {
            for (int v = 0; v < n; v++) j[v] = __builtin_popcount(mask & adjm[v]);
            for (int v = 0; v < n; v++)
                codes[v] = (unsigned short)((((mask >> v) & 1) << 12) | (deg[v] << 6) | j[v]);
            sort(codes, codes + n);
            Key key{};  // zero-initialised tail for n < 16
            for (int v = 0; v < n; v++) key.w[v / 4] |= (uint64_t)codes[v] << (16 * (v % 4));
            long long missed = 0;
            for (int v = 0; v < n; v++) {
                if ((mask >> v) & 1) continue;
                long long p = 1;
                int used = 0;
                unsigned t = adjm[v];
                while (t) {
                    int u = __builtin_ctz(t); t &= t - 1;
                    if (!((mask >> u) & 1) && j[u] > 0) {
                        p *= (1LL << j[u]) + 1;
                        used += j[u] + 1;
                    }
                }
                missed += p << (n - 1 - j[v] - used);
            }
            auto it = mp.find(key);
            if (it == mp.end()) {
                mp.emplace(key, G{missed, mask, missed, mask});
            } else {
                G& g = it->second;
                if (missed < g.mn) { g.mn = missed; g.amn = mask; }
                if (missed > g.mx) { g.mx = missed; g.amx = mask; }
                int gap = (int)(g.mx - g.mn);
                if (gap > bestgap) { bestgap = gap; besta = g.amn; bestb = g.amx; }
            }
        }
        printf("%d %d %d %d\n", n, bestgap, besta, bestb);
    }
    return 0;
}