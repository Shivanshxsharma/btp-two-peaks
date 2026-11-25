# Stricter cut detection: home drawing real power (>=0.05 kW every block for 1 h before AND the counterfactual during the cut >=0.05), abrupt drop, >=N other homes of the same region also drop at the same block
import sys; sys.path.insert(0,'D:/btp-dr-research/model')
import numpy as np, pandas as pd, pilot_rebound as R
df=R.load(); rng=np.random.default_rng(2); H={}
for d,g in df.groupby('d'):
    y=np.full(96*915,np.nan); y[g.t.values]=g.kw.values; H[d]=(y,g.Region.iloc[0],g.Householdtype.iloc[0])
out=[]
for d,(y,reg,typ) in H.items():
    off=np.isnan(y)|(y<R.Z); s,e=R.runs(off); on=np.where(~off)[0]
    base=np.nanmedian(y[y>R.Z]) if (y>R.Z).any() else 0
    def add(a,b,tag,zero):
        m=R.measure(y,off,a,b)
        if not m: return
        C=m['lost']/(m['n']*.25)
        if C<0.05: return
        out.append(dict(home=d,region=reg,typ=typ,tag=tag,n=m['n'],zero=zero,hour=(a%96)//4,month=(pd.Timestamp('2018-01-01')+pd.Timedelta(minutes=15*int(a))).month,lost=m['lost'],lost_adj=m['lost_adj'],pre=m['pre'],cpk=C,**{f'p{i}':m['post'][i] for i in range(16)}))
    for a,b in zip(s,e):
        n=b-a
        if n<2 or n>24 or a<R.PRE+96 or b+R.POST+96>len(y) or off[a-R.PRE:a].any() or off[b:b+R.POST].any(): continue
        if (y[a-R.PRE:a]<0.05).any(): continue
        # others off at the middle of the run in same region
        oth=[x for x,(yy,rr,tt) in H.items() if x!=d and rr==reg]; mid=(a+b)//2
        sim=sum((not np.isnan(H[x][0][a-2])) and H[x][0][a-2]>0.02 and (np.isnan(H[x][0][mid]) or H[x][0][mid]<R.Z) for x in oth)
        add(a,b,'cut_sim' if sim>=1 else 'cut_alone',float(np.isnan(y[a:b]).mean()))
    for _ in range(300):
        a=int(rng.choice(on)); b=a+int(rng.choice([2,3,4,6,8]))
        if a<R.PRE+96 or b+R.POST+96>len(y) or off[a-R.PRE:b+R.POST].any() or (y[a-R.PRE:a]<0.05).any(): continue
        add(a,b,'placebo',0.)
r=pd.DataFrame(out); r.to_csv('D:/btp-dr-research/results/pilot_rebound2.csv',index=False); P=[f'p{i}' for i in range(16)]
def rep(name,x):
    if x.home.nunique()<3: print(name,'few');return
    L=x.lost.sum(); gb={h:(z.lost.sum(),z[P].values.sum()) for h,z in x.groupby('home')}; K=list(gb)
    B=[ (lambda s:sum(gb[h][1] for h in s)/sum(gb[h][0] for h in s))(rng.choice(K,len(K))) for _ in range(800)]
    c=np.cumsum(x[P].sum().values)/L
    print('%-26s ev %5d homes %3d  first15min extra kW %.3f (normal %.2f)  recovered 1h %.2f 2h %.2f 4h %.2f [%.2f %.2f]  adj4h %.2f'%(name,len(x),x.home.nunique(),x.p0.mean()*4,x.cpk.mean(),c[3],c[7],c[15],*np.percentile(B,[5,95]),x[P].values.sum()/x.lost_adj.sum()))
for t in ['cut_sim','cut_alone','placebo']: rep(t,r[r.tag==t])
c=r[r.tag.str.startswith('cut')]
for g,x in c.groupby('region'): rep(g,x)
for g,x in c.groupby('typ'): rep(g,x)
for nm,q in (('n 2-4',c.n<=4),('n5-8',(c.n>4)&(c.n<=8)),('n9-24',c.n>8),('summer',c.month.isin([4,5,6])),('monsoon',c.month.isin([7,8,9])),('winter',c.month.isin([11,12,1,2])),('missing rows',c.zero>.5),('zero rows',c.zero<.5),('evening 17-22',c.hour.between(17,22)),('day 9-16',c.hour.between(9,16)),('night',(c.hour>=23)|(c.hour<6)),('AC homes summer',(c.typ=='With Air Conditioners')&c.month.isin([4,5,6]))): rep(nm,c[q])
