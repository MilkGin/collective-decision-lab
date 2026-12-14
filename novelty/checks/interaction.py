"""Paired interaction contrast, short window effect minus cumulative window effect."""
import pandas as pd,numpy as np
s=pd.read_csv('subject06.csv').pivot(index='subject',columns='rule',values='accuracy')
t=pd.read_csv('stable06.csv',index_col=0)
x=pd.DataFrame({'recent':s.endogenous-s.random_voter,'history':t.rolling_self-t.rolling_redraw})
x['interaction']=x.recent-x.history
x*=100
print(x.round(3));print(x.mean())
print('paired percentile interval (subjects)',np.quantile(np.random.default_rng(135711).choice(x.interaction,(20000,len(x))).mean(1),[.025,.975]))
x.to_csv('interaction.csv')
