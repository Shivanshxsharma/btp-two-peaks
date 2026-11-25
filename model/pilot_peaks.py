import numpy as np,pandas as pd
import pilot_rebound; df=pilot_rebound.load(); df['date']=pd.to_datetime(df.date,format='%m/%d/%Y')
print(df.groupby(['Region',df.date.dt.year]).date.agg(['min','max','nunique']))
D='D:/btp-dr-research/data/emarc/'
info=pd.read_csv(D+'household_info.tab',sep='\t')
allb=pd.read_csv(D+'load_blocks.csv',encoding='utf-8-sig');allb.columns=['d','b','date','kw'];allb['date']=pd.to_datetime(allb.date,format='%m/%d/%Y')
allb=allb.merge(info,left_on='d',right_on='deploymentid')
for yr in (2018,2019):
    x=df[(df.Region=='Pune city')&(df.date.dt.year==yr)]
    W=x.pivot_table(index=['date','b'],columns='d',values='kw');W=W[W.notna().sum(axis=1)>=15]
    a=W.mean(axis=1)
    m=a.groupby(a.index.get_level_values(0).month)
    print(yr,'monthly max kW/home and clock hour:',{k:(round(g.max(),3),g.idxmax()[1]/4) for k,g in m})
    top=a.sort_values(ascending=False).head(60); print('  top60 quarter hours: month counts',pd.Series(top.index.get_level_values(0).month).value_counts().to_dict(),'hours',pd.Series(top.index.get_level_values(1)//4).value_counts().to_dict())
    h=a.groupby([a.index.get_level_values(0).month,a.index.get_level_values(1)//4]).mean().unstack(0).round(2); print(h[[1,5,7,10,12]].T.to_string())
ap=allb[(allb.Deploymenttype=='appliance')&(allb.Region=='Pune city')&(allb.date.dt.year==2019)]
for t,g in ap.groupby('Householdtype'):
    s=g.groupby('d').kw.agg(['mean','max',lambda v:(v>1).mean()]); print(t,'appliance meters: max kW by meter',s['max'].round(2).tolist())
    w=g[g.date.dt.month.isin([12,1])].groupby(g.b//4).kw.mean().round(3).tolist(); u=g[g.date.dt.month.isin([4,5])].groupby(g.b//4).kw.mean().round(3).tolist(); print('  winter by hour',w,'\n  summer by hour',u)
