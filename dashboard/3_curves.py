"""Right flags found as the daily list grows, final test 1, averaged over 5 picks. Feeds the team-size page."""
import json,polars as pl,numpy as np
B='/tmp/aml/final/';K=[25,50,75,100,150,200,300,400,500,750,1000,1500,2000,3000,4000,5000,6000,8000,10000,15000,20000];out={'k':K}
p5=pl.read_parquet(B+'pattern2b.parquet').with_columns(h=pl.lit(True))
for v in('simple','network','case_focus'):
    for hard in(False,True):
        for dd in(9,10):
            r=[]
            for i in range(1,6):
                s=pl.read_parquet(f'{B}s_7_{i}_{v}.parquet',columns=['a','d','y','s']).filter(pl.col('d')==dd)
                if hard: s=s.join(p5,on=['a','d'],how='anti')
                c=s.sort('s',descending=True,maintain_order=True)['y'].cum_sum().to_numpy();r.append([float(c[k-1]) for k in K]);tot=int(c[-1])
            out[f"{v}_{'harder' if hard else 'main'}_{dd}"]=np.mean(r,0).tolist();out[f"total_{'harder' if hard else 'main'}_{dd}"]=tot
json.dump(out,open('data/curves.json','w'))
