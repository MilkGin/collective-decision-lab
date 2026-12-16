"""正则点处预算曲线的单侧斜率（稀疏缺陷极限，浮点探索）。
在 d-正则树里放一个度为 d+e 的孤立缺陷（e=+1,+2,-1,...）：指向缺陷的消息不变（仍为 z），
背离缺陷的消息逐层为 m_1 = r+p z^{d+e-1}, m_{i+1} = r+p z^{d-2} m_i；第 i 层有 (d+e)(d-1)^{i-1} 个点，f_i = z^{d-1} m_i。
z-m_i 逐层乘 a=p z^{d-2}，故每单位平均度的覆盖增益 = [ (z^d - z^{d+e}) + (d+e) z^{d-1} (z-m_1)/(1-(d-1)a) ] / e 。"""
import sys
from regular_exact import regpoint, cstar
def slope(p, d, e):
    z, fr = regpoint(p, d); r = 1-p; k = d+e
    a = p*z**(d-2)                      # 外部线性响应的逐层衰减率，(d-1)a<1
    tot = z**d-z**k + k*z**(d-1)*(z-(r+p*z**(k-1)))/(1-(d-1)*a)
    return tot/e
if __name__ == "__main__":
    for p, d in [(float(a), int(b)) for a, b in zip(sys.argv[1::2], sys.argv[2::2])]:
        c, fr = cstar(p, d)
        print(f"p={p} d={d}: 右斜率(+1) {slope(p,d,1):.8f}  (+2) {slope(p,d,2):.8f} | 简单收费斜率 {(c-fr)/d:.8f} | 左斜率(-1) {slope(p,d,-1):.8f}  (-2) {slope(p,d,-2):.8f}")
