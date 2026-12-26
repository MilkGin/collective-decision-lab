// Edge-subset Mobius transform for 4 <= n <= 8. No external data.
// Output one JSON array [A,B], indexed by powers of s and then p.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Mask = std::uint32_t;

struct Host {
    int n, m = 0, shocks = 0;
    std::array<int, 26> a{}, b{};
    std::array<Mask, 26> adjacent{};
    std::vector<std::int32_t> mob;

    Host(int order, bool together) : n(order) {
        for (int i = 0; i < n; ++i)
            for (int j = i+1; j < n; ++j) {
                if (i == 0 && j == 1) continue;
                if (together ? (i == 0 && j == 2) : (i == 2 && j == 3)) continue;
                a[m] = i;
                b[m] = j;
                for (int e = 0; e < m; ++e)
                    if (a[e] == i || b[e] == i || a[e] == j || b[e] == j) {
                        adjacent[e] |= Mask(1) << m;
                        adjacent[m] |= Mask(1) << e;
                        ++shocks;
                    }
                ++m;
            }
        mob.resize(Mask(1) << m);
    }

    // Each byte holds the set of vertices reachable from that vertex.
    void mark(int e, Mask mask, std::array<unsigned char, 8> parts) {
        if (parts[0] == (1 << n)-1) {
            for (Mask i = mask; i < mask+(Mask(1)<<e); ++i) mob[i] = 1;
            return;
        }
        if (!e) return;
        --e;
        mark(e, mask, parts);
        const int merged = parts[a[e]] | parts[b[e]];
        for (int j = 0; j < n; ++j)
            if (merged & (1 << j)) parts[j] = merged;
        mark(e, mask | (Mask(1) << e), parts);
    }

    void output() {
        mark(m, 0, {1,2,4,8,16,32,64,128});
        const Mask end = Mask(1) << m;
        // Each entry stays within 2^m. Sums of magnitudes are at most 3^m.
        for (Mask bit = 1; bit < end; bit <<= 1)
            for (Mask base = 0; base < end; base += 2*bit)
                for (Mask k = 0; k < bit; ++k)
                    mob[base+bit+k] -= mob[base+k];
        std::vector<std::vector<std::int64_t>> c(m+1, std::vector<std::int64_t>(shocks+1));
        Mask marked = 0;
        int edges = 0, hit = 0;
        for (Mask j = 1; j < end; ++j) {
            int e = __builtin_ctz(j);
            Mask bit = Mask(1) << e;
            int change = (marked & bit) ? -1 : 1;
            hit += change*__builtin_popcount(adjacent[e] & ~marked);
            edges += change;
            marked ^= bit;
            c[edges][hit] += mob[marked];
        }
        std::cout << '[';
        for (int i = 0; i <= m; ++i) {
            std::cout << (i ? ",[" : "[");
            for (int j = 0; j <= shocks; ++j) std::cout << (j ? "," : "") << c[i][j];
            std::cout << ']';
        }
        std::cout << ']';
    }
};

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    int n = std::stoi(argv[1]);
    if (n < 4 || n > 8) return 2;
    std::cout << '[';
    Host(n, false).output();
    std::cout << ',';
    Host(n, true).output();
    std::cout << "]\n";
}
