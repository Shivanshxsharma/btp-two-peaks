# Limit, don't cut: summer evenings/nights. To reduce community load by X%, compare (a) cut a random X% of homes fully, (b) one equal power cap on every home.
import numpy as np,pandas as pd
D='D:/btp-dr-research/data/emarc/'
info=pd.read_csv(D+'household_info.tab',sep='\t')
df=pd.read_csv(D+'load_blocks.csv',encoding='utf-8-sig');df.columns=['d','b','date','kw']
df=df.merge(info,left_on='d',right_on='deploymentid');df=df[df.Deploymenttype=='Mainline'];df['date']=pd.to_datetime(df.date,format='%m/%d/%Y')

for reg,mons in (('Pune city',[4,5]),('Pune city',[12,1]),('Aurangabad',[4,5]),('Gonda',[5,6]),('Kanpur rural',[5,6])):
    x=df[(df.Region==reg)&df.date.dt.year.isin([2018,2019])&df.date.dt.month.isin(mons)]
    W=x.pivot_table(index=['date','b'],columns='d',values='kw')
    W=W[W.notna().sum(axis=1)>=8]
    if W.empty: continue
    agg=W.mean(axis=1); top=W[agg>=agg.quantile(.95)]   # tightest 5% of quarter-hours
    print(reg,mons,'homes',W.shape[1],'mean peak kW/home %.3f'%agg.loc[top.index].mean(),'top hours',pd.Series(top.index.get_level_values(1)//4).value_counts().head(5).to_dict())
    for X in (.1,.2,.3):
        rows=[]
        for _,r in top.sample(min(300,len(top)),random_state=1).iterrows():
            v=r.dropna().values; tgt=(1-X)*v.sum(); lo,hi=0,v.max()
            for _ in range(50):
                c=(lo+hi)/2
                if np.minimum(v,c).sum()>tgt: hi=c
                else: lo=c
            ess=np.minimum(v,.3)                 # first 300 W treated as essential (fan, light, fridge)
            rows.append((c,(v>c).mean(),(ess-np.minimum(ess,c)).sum()/ess.sum(),X))
        a=np.array(rows); print('   reduce %2d%%: cap %.2f kW median [%.2f-%.2f]; homes touched %.0f%%; essential energy lost: cap %.1f%% vs blackout of homes %.0f%%'%(X*100,np.median(a[:,0]),*np.percentile(a[:,0],[10,90]),100*a[:,1].mean(),100*a[:,2].mean(),100*X))
# AC shape
ap=pd.read_csv(D+'load_blocks.csv',encoding='utf-8-sig');ap.columns=['d','b','date','kw']
m=df[(df.Region=='Pune city')&df.date.dt.year.isin([2019])]
for t,g in m.groupby('Householdtype'):
    hot=g[g.date.dt.month.isin([4,5])].groupby(g.b//4).kw.mean(); cold=g[g.date.dt.month.isin([12,1])].groupby(g.b//4).kw.mean()
    print(t,'Apr-May minus Dec-Jan by hour',(hot-cold).round(2).tolist())
