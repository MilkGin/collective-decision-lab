import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.ticker import PercentFormatter
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
font=fm.findfont(fm.FontProperties(family=['Noto Sans CJK JP']))
print(font)
plt.rcParams.update({'font.family':['Noto Sans CJK JP','DejaVu Sans'],'font.size':10,'text.color':'#192F3D','axes.labelcolor':'#192F3D','xtick.color':'#425967','ytick.color':'#192F3D','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'xtick.major.size':0,'ytick.major.size':0,'svg.fonttype':'none','axes.unicode_minus':False})
teal='#00766a';blue='#285786';sand='#b25229'
d=pd.read_csv('../decision13/effects.csv')
f,ax=plt.subplots(1,2,figsize=(8.4,2.8),sharex=True,sharey=True)
for i,(name,col) in enumerate([('均匀标号树',teal),('偏好连接树',blue)]):
    a=ax[i]
    a.set_xlim(-1,101);a.set_ylim(-.57,3.58)
    a.set_xticks([0,25,50,75,100]);a.xaxis.set_major_formatter(PercentFormatter(100,decimals=0));a.set_axisbelow(True);a.grid(axis='x',color='#d9e2e4',lw=.7)
    a.set_title(name+'   /   30 张图',loc='left',size=11,pad=10)
    for j,q in enumerate(['r1','r1D','r2','r3']):
        v=d[(d.summary==q)&((d.graph//30)==i)].over_share.to_numpy()*100
        b=3-j
        a.scatter(v,b+np.random.default_rng(511+j).uniform(-.19,.19,len(v)),s=13,alpha=.36,color=col,lw=0)
        a.scatter([v.mean()],[b],s=50,color=col,marker='D',zorder=2,ec='white',lw=.8)
        a.text(v.mean()+4 if v.mean()<65 else v.mean()-4,b+.27,f'{v.mean():.2f}%',ha='left' if v.mean()<65 else 'right',va='center',color=col,fontsize=9.5)
    a.set_yticks([3,2,1,0],['一跳','一跳＋距离','两跳','三跳'])
f.subplots_adjust(left=.128,right=.975,bottom=.14,top=.84,wspace=.13)
f.savefig('trees.svg');plt.close(f)
z=pd.read_csv('../jury06/inference.csv').set_index(['task','contrast'])
f,a=plt.subplots(figsize=(8.4,2.9))
a.axvline(0,color='#8a9ba4',lw=1.0);a.axvline(.5,color='#b25229',lw=1,ls='--')
a.axhspan(-.48,.49,color='#edf5f3',zorder=-2)
a.set_xlim(-1.15,3.5);a.set_ylim(-.52,3.52)
a.set_xticks([-1,0,.5,1,2,3]);a.set_xticklabels(['−1','0','0.5','1','2','3'])
a.set_axisbelow(True);a.grid(axis='x',color='#dde4e8',lw=.6)
for i,(code,color,label,mark,dy) in enumerate([('C_I_R',teal,'交叉评分（主检验）','o',.155),('S_I_R',blue,'同组评分（次要比较）','s',-.155)]):
    y=np.array([3,2,1,0])+dy
    v=z.loc[[(k,code) for k in ['ARC','HS','WG','macro']]]
    a.errorbar(v.estimate,y,xerr=[v.estimate-v.tlo,v.thi-v.estimate],lw=1.6,capsize=3,color=color,marker=mark,markersize=5,label=label,ls='none')
    for q,y0 in zip(v.itertuples(),y):
        a.text(1.04 if i==0 else 1.168,y0,f'{q.estimate:+.3f}',transform=a.get_yaxis_transform(),va='center',color=color,fontsize=10)
a.set_yticks([3,2,1,0],['ARC-Challenge','HellaSwag','WinoGrande','三任务等权'])
a.legend(loc='lower left',bbox_to_anchor=(-.02,1.0),fontsize=10,frameon=False,ncol=2,handlelength=1)
for x,s,col in [(1.04,'交叉',teal),(1.168,'同组',blue)]:a.text(x,1.07,s,color=col,transform=a.transAxes,fontsize=10)
a.set_xlabel('评分记忆的交互效应 I（准确率百分点）',labelpad=5)
f.subplots_adjust(left=.155,right=.795,bottom=.185,top=.82)
f.savefig('jury.svg');plt.close(f)
