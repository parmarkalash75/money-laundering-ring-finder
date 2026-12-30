"""Do any features use the answer or the future? Same day's features, built with and without later days, must be identical."""
import polars as pl,numpy as np,json
print('answer columns among features:',[c for c in json.load(open('/tmp/aml/medium/run/cols.json')) if c in('y','ny','ring')])
for n in('f3','rule','pattern2b','links'):
    a=pl.scan_parquet(f'/tmp/aml/rehearsal/{n}.parquet').collect();b=pl.scan_parquet(f'/tmp/aml/final/{n}.parquet').filter(pl.col('d')<=8).collect();k=['a','d']+(['b'] if n=='links' else []);a,b=a.sort(k),b.sort(k);bad=[]
    for c in a.columns:
        if a[c].dtype==pl.String: e=(a[c]!=b[c]).sum()
        else: p,q=[x[c].cast(pl.Float64).fill_null(-1).to_numpy() for x in(a,b)];e=int((np.abs(p-q)>1e-6*(np.abs(p)+np.abs(q))+1e-5).sum())
        if e: bad.append((c,e))
    print(n,a.shape==b.shape,'columns changed by knowing 9-10 Sept:',bad)
# like for like: same share of the day's laundering accounts
B='/tmp/aml/medium/run/'
for nm,BB,T,D in(('small',"/tmp/aml/final/",7,(9,10)),('medium',B,13,(15,16))):
    p5=pl.read_parquet(BB+'pattern2b.parquet')
    for v in('simple','network','case_focus'):
        r=[]
        for i in range(1,6):
            s=pl.read_parquet(f'{BB}s_{T}_{i}_{v}.parquet',columns=['a','d','y','s']).join(p5,on=['a','d'],how='anti')
            for d in D: c=s.filter(pl.col('d')==d).sort('s',descending=True)['y'].to_numpy();k=int(round(.2*c.sum()));r.append((c[:k].mean(),k))
        print(nm,v,'harder: list as long as 20% of the laundering accounts, share right',round(float(np.mean([x[0] for x in r])),3),'list length',np.mean([x[1] for x in r]))
