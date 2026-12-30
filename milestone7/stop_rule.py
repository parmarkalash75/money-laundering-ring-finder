"""How long the list gets under the rule 'stop when fewer than 1 in 5 of the last 50 checks is right'. Stored scores only."""
import json,polars as pl,numpy as np
S={'practice 7-8 Sept':('/tmp/aml/rehearsal/',5,(7,8)),'final test 1':('/tmp/aml/final/',7,(9,10)),'final test 2':('/tmp/aml/medium/run/',13,(15,16))};out={}
for nm,(B,T,D) in S.items():
    p5=pl.read_parquet(B+'pattern2b.parquet')
    for h in('main','harder'):
        for d in D:
            r=[]
            for i in range(1,6):
                s=pl.scan_parquet(f'{B}s_{T}_{i}_case_focus.parquet').select('a','d','y','s').filter(pl.col('d')==d).collect()
                if h=='harder': s=s.join(p5,on=['a','d'],how='anti')
                y=s.sort('s',descending=True,maintain_order=True)['y'].to_numpy();b=y[:20000].reshape(-1,50).sum(1);k=int(np.argmax(b<10))*50+50;r.append((k,int(y[:k].sum()),int(y.sum())))
            out[f'{nm}|{h}|{d}']=[(np.mean([x[j] for x in r])).round(1) for j in range(3)]+[[x[0] for x in r]];print(nm,h,d,out[f'{nm}|{h}|{d}'])
json.dump({k:[float(z) if not isinstance(z,list) else z for z in v] for k,v in out.items()},open('stop_rule.json','w'),indent=1)
