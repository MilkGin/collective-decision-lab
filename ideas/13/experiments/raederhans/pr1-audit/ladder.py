"""[d, d+1] 窗口内预算曲线的精细结构（浮点探索）。
"阶梯族"：低度侧 A_j —— d 度点有 j 个 D=d+1 度邻居、d-j 个 d 度邻居，D 度点只连 d 度点（j=0 正则 d，j=d 双正则）；
          高度侧 B_j —— D 度点有 j 个 d 度邻居、D-j 个 D 度邻居，d 度点只连 D 度点（j=0 正则 D，j=D 双正则）。
先算这 2d+2 个点，取其上凸包，再用 enum_types 的凹包模式穷举 k 类型结构看是否有点落在凸包之上。"""
import subprocess, sys
def two(p, nA, nB, it=10**6):
    """两类型结构：nA=[A→A, A→B]，nB=[B→A, B→B]。返回 (均度, S)。消息 m[i][j] = 从 i 类点发往 j 类邻居。"""
    n = [nA, nB]; m = [[1-p]*2 for _ in range(2)]
    for _ in range(it):
        new = [[0.0]*2 for _ in range(2)]; diff = 0
        for i in range(2):
            for j in range(2):
                if n[i][j] == 0: continue
                prod = 1.0
                for k in range(2):
                    e = n[i][k]-(1 if k == j else 0)
                    prod *= m[k][i]**e if e else 1.0
                new[i][j] = 1-p+p*prod; diff += abs(new[i][j]-m[i][j])
        m = new
        if diff < 1e-17: break
    f = [1.0, 1.0]
    for i in range(2):
        for k in range(2):
            if n[i][k]: f[i] *= m[k][i]**n[i][k]
    wA = 1.0; wB = wA*nA[1]/nB[0] if nB[0] else 0.0     # w_A n_AB = w_B n_BA
    deg = [sum(nA), sum(nB)]
    return (wA*deg[0]+wB*deg[1])/(wA+wB), (wA*(1-f[0])+wB*(1-f[1]))/(wA+wB)
def ladder(p, d):
    D = d+1; pts = []
    for j in range(0, d+1): pts.append((f"A{j}",)+two(p, [d-j, j], [D, 0]))
    for j in range(D-1, -1, -1):
        if j == 0: pts.append(("B0",)+two(p, [D, 0], [D, 0]))
        else: pts.append((f"B{j}",)+two(p, [0, d], [j, D-j])[0:2])
    return pts
def hull(pts):                                   # 上凸包（Andrew）
    P = sorted(pts, key=lambda t: t[1]); H = []
    for q in P:
        while len(H) >= 2 and (H[-1][2]-H[-2][2])*(q[1]-H[-2][1]) <= (q[2]-H[-2][2])*(H[-1][1]-H[-2][1]): H.pop()
        H.append(q)
    return H
if __name__ == "__main__":
    p = float(sys.argv[1]); d = int(sys.argv[2]); kmax = int(sys.argv[3]); dmax = int(sys.argv[4]); dmin = int(sys.argv[5])
    pts = ladder(p, d); H = hull(pts); names = {h[0] for h in H}
    lo, hi = pts[0], pts[-1]
    for nm, dg, S in pts:
        chord = lo[2]+(hi[2]-lo[2])*(dg-lo[1])/(hi[1]-lo[1])
        print(f"  {nm:>3} 均度 {dg:.6f}  S={S:.12f}  高出正则弦 {S-chord:+.3e}  {'凸包顶点' if nm in names else '（包内）'}")
    lines = []
    for a, b in zip(H, H[1:]):
        s = (b[2]-a[2])/(b[1]-a[1]); lines.append((a[2]-s*a[1], s))
    print("  各段斜率:", " ".join(f"{s:.6f}" for _, s in lines))
    env = dict(LINES=";".join(f"{a!r},{s!r}" for a, s in lines), DLO=str(d), DHI=str(d+1), DMINV=str(dmin))
    for k in range(2, kmax+1):
        r = subprocess.run(["./enum_types", str(k), str(dmax), "0", "1e-11", str(p)], env=env, capture_output=True, text=True)
        hits = r.stdout.strip().splitlines()
        print(f"  k={k}: {r.stderr.strip()}  超过阶梯凸包的结构 {len(hits)} 个")
        for h in sorted(hits, reverse=True)[:5]: print("     ", h[:200])
