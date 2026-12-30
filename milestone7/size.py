"""Milestone 7: the size decision with margins of error. Final test 1, main list. Reads stored scores only.
Ranges: 200 resamples of accounts, all 5 random picks, treating accounts as independent."""
import json,polars as pl,numpy as np
B='/tmp/aml/final/';rng=np.random.default_rng(0);f3=pl.scan_parquet(B+'f3.parquet').filter(pl.col('d')>=9).select('a','d',busy=pl.col('nin').fill_null(0)+pl.col('nout').fill_null(0)).collect()
base=pl.read_parquet(B+'s_7_1_simple.parquet',columns=['a','d','y']).filter(pl.col('d')>=9).join(f3,on=['a','d'],how='left',maintain_order='left')
acc=base['a'].to_physical() if base['a'].dtype==pl.Categorical else base['a'].rank('dense').cast(pl.Int64)-1
acc=acc.to_numpy();y=base['y'].to_numpy().astype(float);d=base['d'].to_numpy();n=acc.max()+1
R={}
for v in('simple','network','case_focus'):
    for i in range(1,6):
        s=base.select('a','d').join(pl.read_parquet(f'{B}s_7_{i}_{v}.parquet',columns=['a','d','s']),on=['a','d'],how='left',maintain_order='left')['s'].to_numpy()
        for x in(9,10): j=np.flatnonzero(d==x);R[v,i,x]=j[np.argsort(-s[j],kind='stable')]
for x in(9,10): j=np.flatnonzero(d==x);R['busiest',1,x]=j[np.argsort(-base['busy'].to_numpy()[j],kind='stable')]
def ev(w):
    o={}
    for v,P in(('busiest',[1]),('simple',range(1,6)),('network',range(1,6)),('case_focus',range(1,6))):
        f=[];q=[]
        for x in(9,10):
            for i in P:
                r=R[v,i,x];cw=np.cumsum(w[acc[r]]);cy=np.cumsum(w[acc[r]]*y[r]);f.append((x,i,np.interp([100,300,500],cw,cy),cy[-1],cw,cy))
        o[v]=(np.mean([a[2] for a in f],0),np.mean([a[3] for a in f]),{x:np.mean([a[2][1] for a in f if a[0]==x]) for x in(9,10)},f)
    t={x:o['case_focus'][2][x] for x in(9,10)}
    same={v:np.mean([a[4][min(np.searchsorted(a[5],t[a[0]]),len(a[4])-1)] for a in o[v][3]]) for v in o}
    sd={v:{x:np.mean([a[4][np.searchsorted(a[5],t[x])] for a in o[v][3] if a[0]==x]) for x in(9,10)} for v in o}
    return dict(found300=o['case_focus'][0][1],share300=o['case_focus'][0][1]/o['case_focus'][1],found300_none=o['simple'][0][1],found300_busy=o['busiest'][0][1],same_none=same['simple'],same_net1=same['network'],same_busy=same['busiest'],saving_vs_none=1-300/same['simple'],saving_vs_busy=1-300/same['busiest'],next200=(o['case_focus'][0][2]-o['case_focus'][0][1])/200),sd
P,sd=ev(np.ones(n));b=[ev(rng.poisson(1,n).astype(float))[0] for _ in range(200)]
out={k:dict(value=round(float(P[k]),3),low=round(float(np.quantile([z[k] for z in b],.025)),3),high=round(float(np.quantile([z[k] for z in b],.975)),3)) for k in P};out['same_by_day']={v:{str(x):float(q) for x,q in z.items()} for v,z in sd.items()}
json.dump(out,open('size.json','w'),indent=1)
for k,v in out.items(): print(k,v)
