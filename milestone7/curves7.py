"""Milestone 7: laundering accounts found as the daily list grows, all four methods, practice days and both final tests.
Reads stored scores only. Changes no model."""
import json,polars as pl,numpy as np
K=[25,50,75,100,150,200,250,300,350,400,500,750,1000,1500,2000,3000,4000,5000,6000,8000,10000,15000,20000]
S={'practice 7-8 Sept':('/tmp/aml/rehearsal/',5,(7,8)),'final test 1':('/tmp/aml/final/',7,(9,10)),'final test 2':('/tmp/aml/medium/run/',13,(15,16))};out={'k':K}
for nm,(B,T,D) in S.items():
    p5=pl.read_parquet(B+'pattern2b.parquet');out[nm]={}
    for v in('simple','network','case_focus'):
        for h in('main','harder'):
            for d in D:
                r=[]
                for i in range(1,6):
                    s=pl.scan_parquet(f'{B}s_{T}_{i}_{v}.parquet').select('a','d','y','s').filter(pl.col('d')==d).collect()
                    if h=='harder': s=s.join(p5,on=['a','d'],how='anti')
                    c=s.sort('s',descending=True,maintain_order=True)['y'].cum_sum().to_numpy();r.append([int(c[k-1]) for k in K]);tot=int(c[-1])
                out[nm][f'{v}|{h}|{d}']=dict(found=np.mean(r,0).round(1).tolist(),total=tot)
json.dump(out,open('curves7.json','w'))
for nm in S:
    for h in('main','harder'):
        ks=[k for k in out[nm] if k.startswith('case_focus|'+h)];a=np.mean([out[nm][k]['found'] for k in ks],0);print(nm,h,'total',np.mean([out[nm][k]['total'] for k in ks]),'| next checks right %:',[(K[i+1],round((a[i+1]-a[i])/(K[i+1]-K[i])*100)) for i in range(2,len(K)-6)])
