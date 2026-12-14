"""Render a self-contained six-page print handout. No network calls."""
from pathlib import Path
import subprocess,base64
text=Path('summary.md').read_text().split('\n----\n')
css="""
@page{size:A4;margin:0}
:root{--ink:#172f3e;--teal:#006c62;--faint:#607481}
*{box-sizing:border-box}
body{font-family:'Noto Sans CJK SC',sans-serif;color:var(--ink);margin:0;background:#edf2f1}
article{position:relative;width:210mm;height:297mm;background:white;margin:9mm auto;padding:15mm 17mm 17mm;break-after:page;font-size:10.35pt;line-height:1.66;letter-spacing:.003em}
article:last-child{break-after:auto}
header,footer{display:flex;justify-content:space-between;align-items:center;color:var(--faint);font-size:8.4pt;letter-spacing:.05em}
header{border-top:1.2mm solid var(--teal);padding-top:3mm;line-height:1}
header b{color:var(--teal);letter-spacing:.09em}
footer{position:absolute;left:17mm;right:17mm;bottom:10mm;border-top:.28mm solid #cbd8d9;padding-top:2mm}
footer b{color:var(--teal)}
h1,h2{line-height:1.32;letter-spacing:-.02em}
h1{font-family:'Noto Serif CJK SC';font-size:20.6pt;margin:8mm 0 5mm;font-weight:bold}
h2{font-size:13.7pt;color:var(--teal);margin:6.2mm 0 2.5mm;font-weight:bold}
p{margin:2.6mm 0;line-break:strict;orphans:2;widows:2}
h1+p{font-size:10.9pt;line-height:1.7}
p:has(>em:only-child){line-height:1.55;color:var(--faint);font-size:9.1pt;margin:2mm 0 3mm}
em{font-style:normal}
strong{font-weight:700;color:#063e41}
a{color:#006c62;text-decoration:underline;text-decoration-color:#8fc0b7;text-underline-offset:2px}
blockquote{margin:4.5mm 0;padding:2.8mm 4mm;background:#ecf6f3;border-left:1.2mm solid var(--teal);font-size:10pt}
blockquote p{margin:0}
table{border-spacing:0;width:100%;border-collapse:collapse;font-size:9.45pt;line-height:1.5;table-layout:auto;margin:3.5mm 0}
th{background:#193f4b;color:white;text-align:left;font-weight:500}
td,th{padding:1.8mm 2.3mm;vertical-align:middle}
td{border-bottom:.18mm solid #dfeae8}
tr:nth-child(even) td{background-color:#f2f6f5}
article:first-child td{padding:2.6mm}
article:first-child td:first-child{width:35%}
article:first-child td:last-child{width:24%}
article:nth-child(2) td:first-child{width:28%}
img{display:block;width:100%;height:auto;margin:2mm 0 0}
@media print{body{background:white;-webkit-print-color-adjust:exact;print-color-adjust:exact}article{margin:0}}
"""
labels=['论文判断','13　理论设计','13　拓扑检验','13　外推与边界','06　跨题库验证','06　机制复验']
page='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>13 与 06 的实验设计与论文证据</title><style>'+css+'</style></head><body>'
for i,(item,label) in enumerate(zip(text,labels)):
    s=subprocess.run(['pandoc','-f','markdown-simple_tables-multiline_tables','-t','html5','--wrap=none'],input=item,text=True,capture_output=True,check=True).stdout
    for fig in ['trees','jury']:
        if 'FIGURE_'+fig.upper() in s:
            url=base64.b64encode(Path(fig+'.svg').read_bytes()).decode()
            s=s.replace('<p>FIGURE_'+fig.upper()+'</p>','<img alt="'+label+'统计图" src="data:image/svg+xml;base64,'+url+'">')
    import re
    s=re.sub(r'<colgroup>.*?</colgroup>','',s,flags=re.S)
    page+=f'<article><header><b>研究设计与证据　 /　 {label}</b><span>2026.12.13</span></header><main>'+s+f'</main><footer><span>网络信息与群体判断　 ·　 内部研究报告</span><b>0{i+1}　 /　 06</b></footer></article>'
assert page.count('<table>')==6 and page.count('<img ')==2
Path('../paper-evidence.html').write_text(page+'</body></html>')
