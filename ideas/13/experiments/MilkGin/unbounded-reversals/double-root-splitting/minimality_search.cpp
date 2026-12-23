// Exhaustive enumeration for the 14-edge minimality certificate.
//
// For a pair of missing-edge graphs with m edges each, P = Q_B - Q_A satisfies
//   P(1) = P'(1) = 0,
//   sum_{d>=1} d |c_d| = 4 m.
// A double root at L0 > 1 of P makes the pair a candidate for double-root
// splitting (this search is stronger: it keeps all polynomials with a
// multiple real root > 1, regardless of the sign of P'' or K_B-K_A).
//
// For m <= 13, the weighted budget is <= 52.  We enumerate ALL integer
// coefficient vectors c_1..c_D with D <= 52, c_D != 0,
//   sum d |c_d| <= 52 and sum d c_d = 0,
// and set c_0 = -sum_{d>=1} c_d (so P(1)=0).
//
// Necessary squarefree filters:
//   Let P = (L-1)^2 R and remove all further factors (L-1) from R.
//   If R has a multiple root (in particular a multiple root > 1), then for
//   every prime p not dividing lc(R), gcd(R mod p, R' mod p) is nonconstant.
//   We reject as soon as one such prime gives constant gcd.  Survivors are
//   written to stdout for exact verification by verify_minimality.py.
//
// Compile/run:
//   g++ -O2 -std=c++17 minimality_search.cpp -o minimality_search
//   ./minimality_search > finalists.txt
#include <bits/stdc++.h>
using namespace std;

static const int B = 52;
int c[60];
long long total = 0, surv2 = 0, surv3 = 0, finalists = 0;

int deg64(uint64_t x) { return x ? 63 - __builtin_clzll(x) : -1; }

uint64_t poly_mod2(uint64_t a, uint64_t b) {
    int db = deg64(b);
    while (a && deg64(a) >= db) a ^= (b << (deg64(a) - db));
    return a;
}

uint64_t poly_gcd2(uint64_t a, uint64_t b) {
    while (b) {
        uint64_t r = poly_mod2(a, b);
        a = b;
        b = r;
    }
    return a;
}

// Degree of gcd(A, B) in F_p; coefficients are low-to-high, degrees da, db.
int poly_gcd_mod(const int *aa, int da, const int *bb, int db, int p) {
    vector<int> A(da + 1), B(db + 1);
    for (int i = 0; i <= da; i++) {
        int x = aa[i] % p;
        if (x < 0) x += p;
        A[i] = x;
    }
    for (int i = 0; i <= db; i++) {
        int x = bb[i] % p;
        if (x < 0) x += p;
        B[i] = x;
    }
    auto trim = [&](vector<int> &V) {
        while (!V.empty() && V.back() == 0) V.pop_back();
    };
    trim(A);
    trim(B);
    while (!B.empty()) {
        int db2 = (int)B.size() - 1;
        int lead = B.back();
        int inv = 1;
        for (int x = 1; x < p; x++)
            if (lead * x % p == 1) { inv = x; break; }
        while (!A.empty() && (int)A.size() - 1 >= db2) {
            int sh = (int)A.size() - 1 - db2;
            int fac = (long long)A.back() * inv % p;
            if (fac) {
                for (int i = 0; i <= db2; i++) {
                    int idx = i + sh;
                    A[idx] = (A[idx] - (long long)fac * B[i]) % p;
                    if (A[idx] < 0) A[idx] += p;
                }
            }
            trim(A);
        }
        swap(A, B);
    }
    return (int)A.size() - 1;  // 0 means constant gcd -> squarefree mod p
}

void checkvec(int D) {
    total++;
    if (c[D] == 0) return;

    int P[62];
    int sum = 0;
    for (int i = 1; i <= D; i++) sum += c[i];
    P[0] = -sum;
    for (int i = 1; i <= D; i++) P[i] = c[i];

    // Divide P exactly by (L-1)^2 = L^2 - 2L + 1.
    int R[62] = {0}, rem[62];
    for (int i = 0; i <= D; i++) rem[i] = P[i];
    int DR = D - 2;
    for (int k = D; k >= 2; k--) {
        int coef = rem[k];
        R[k - 2] = coef;
        rem[k] -= coef;
        rem[k - 1] += 2 * coef;
        rem[k - 2] -= coef;
    }
    if (rem[1] != 0 || rem[0] != 0) {
        cerr << "division fail D=" << D << " rem " << rem[1] << " " << rem[0] << "\n";
        exit(1);
    }
    if (DR < 1) return;

    // Remove all further factors (L-1) from R.
    while (DR >= 1) {
        int ssum = 0;
        for (int i = 0; i <= DR; i++) ssum += R[i];
        if (ssum != 0) break;
        int Q[62] = {0};
        Q[DR - 1] = R[DR];
        for (int k = DR - 1; k >= 1; k--) Q[k - 1] = R[k] + Q[k];
        if (R[0] + Q[0] != 0) {
            cerr << "factor1 fail\n";
            exit(1);
        }
        memset(R, 0, sizeof(R));
        for (int i = 0; i < DR; i++) R[i] = Q[i];
        DR--;
    }
    if (DR < 1) return;  // all roots at L=1

    // Mod 2 filter (only if leading coefficient is odd).
    if ((R[DR] & 1) != 0) {
        uint64_t Q = 0, dQ = 0;
        for (int i = 0; i <= DR; i++) {
            int ci = ((R[i] % 2) + 2) % 2;
            if (ci) Q |= (1ULL << i);
            if (i >= 1 && (i & 1) && ci) dQ |= (1ULL << (i - 1));
        }
        uint64_t g = poly_gcd2(Q, dQ);
        if (deg64(g) == 0) return;
    }
    surv2++;

    int dR[62];
    for (int p : {3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47}) {
        int lead = ((R[DR] % p) + p) % p;
        if (lead == 0) continue;  // conservative: do not reject on degree drop
        for (int i = 0; i < DR; i++) dR[i] = (long long)(i + 1) * R[i + 1];
        int dg = poly_gcd_mod(R, DR, dR, DR - 1, p);
        if (dg == 0) return;  // squarefree mod p -> squarefree over Q
    }
    surv3++;
    finalists++;

    int bud = 0;
    for (int i = 1; i <= D; i++) bud += i * abs(c[i]);
    cout << "SURV D=" << D << " budget=" << bud << " c1..=";
    for (int i = 1; i <= D; i++) cout << c[i] << ",";
    cout << "\n";
}

void rec(int d, int D, int rem, int s) {
    // Choose c_d for d>=2; at d=1, c_1=-s is forced by sum d c_d = 0.
    if (d == 1) {
        if (abs(s) > rem) return;
        c[1] = -s;
        checkvec(D);
        c[1] = 0;
        return;
    }
    if (abs(s) > rem) return;
    int m = rem / d;
    for (int val = -m; val <= m; val++) {
        int cost = d * abs(val);
        if (cost > rem) continue;
        c[d] = val;
        rec(d - 1, D, rem - cost, s + d * val);
        c[d] = 0;
    }
}

int main() {
    for (int D = 2; D <= B; D++) {
        int m = B / D;
        for (int lead = -m; lead <= m; lead++) {
            if (lead == 0) continue;
            int cost = D * abs(lead);
            if (cost > B) continue;
            c[D] = lead;
            rec(D - 1, D, B - cost, D * lead);
            c[D] = 0;
        }
        if (D % 10 == 0)
            cerr << "D=" << D << " total=" << total << " surv2=" << surv2
                 << " final=" << finalists << "\n";
    }
    cerr << "DONE total=" << total << " surv2=" << surv2
         << " finalists=" << finalists << "\n";
}