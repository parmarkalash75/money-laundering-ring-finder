"""Added after the final test, to give the workload numbers a margin of error. Uses the stored scores only; no model or setting changes.
Resamples accounts within each day; all versions averaged over the 5 random picks inside each resample."""
import polars as pl,numpy as np,json
B='/tmp/aml/final/';r=np.random.default_rng(0);p5=pl.read_parquet(B+'pattern2b.parquet').with_columns(h=pl.lit(True))
S={v:[pl.read_parquet(f'{B}s_7_{k}_{v}.parquet') for k in range(1,6)] for v in('simple','network','case_focus')};b=S['simple'][0];d=b['d'].to_numpy();y=b['y'].to_numpy()
hd=~b.join(p5,on=['a','d'],how='left',maintain_order='left')['h'].fill_null(False).to_numpy()
out={}
for nm,k in(('main',np.ones(len(y),bool)),('harder',hd)):
    G=[]
    pre={dd:[(np.flatnonzero((d==dd)&k)[np.argsort(-S[v][i]['s'].to_numpy()[(d==dd)&k],kind='stable')]) for v in S for i in range(5)] for dd in(9,10)}
    for _ in range(300):
        c=np.zeros((3,5,2));t=np.zeros((3,5))
        for dd in(9,10):
            w=np.zeros(len(y),'i4');q=np.flatnonzero((d==dd)&k);np.add.at(w,r.integers(0,len(q),len(q)),0);cnt=np.bincount(r.integers(0,len(q),len(q)),minlength=len(q));w[q]=cnt
            for j,o in enumerate(pre[dd]):
                wo=w[o];n=np.cumsum(wo);h=np.cumsum(wo*y[o]);i=np.searchsorted(h,.8*h[-1]);c[j//5,j%5,dd-9]=n[i];t[j//5,j%5]+=h[np.searchsorted(n,100)]/2
        m=c.mean((1,2));tt=t.mean(1);G.append([*m,1-m[2]/m[0],1-m[1]/m[0],1-m[2]/m[1],*tt,tt[2]-tt[0],tt[1]-tt[0]])
    out[nm]={n:np.round(np.percentile(z,[2.5,97.5]),3).tolist() for n,z in zip(['checks80_none','checks80_net1','checks80_final','fewer_final_vs_none','fewer_net1_vs_none','fewer_final_vs_net1','top100_none','top100_net1','top100_final','gain_final_vs_none','gain_net1_vs_none'],np.array(G).T)};print(nm,out[nm])
json.dump(out,open('results/final_ranges.json','w'),indent=1)
