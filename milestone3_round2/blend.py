"""blend = plain average of the 'case' and 'case_focus' scores. Written before looking at any blended result."""
import polars as pl,numpy as np,glob,json,re
for p in sorted(glob.glob('/tmp/aml/m3b/s_*_case_focus.parquet')):
    T,k=re.findall(r's_(\d)_(\d)_',p)[0];a=pl.read_parquet(p);b=pl.read_parquet(p.replace('case_focus','case'));assert a['a'].equals(b['a']);s=(a['s']+b['s']).to_numpy();R=dict(T=int(T),pick=int(k),v='blend');y=a['y'].to_numpy()
    for nm,m in(('main',np.ones(len(s),bool)),('harder',~a['p5'].to_numpy())):
        for dd in a['d'].unique().to_list():
            q=(a['d'].to_numpy()==dd)&m;c=np.cumsum(y[q][np.argsort(-s[q],kind='stable')]);R[f'{nm}_{dd}']=[int(c[j-1]) for j in(100,200,500,1000)]+[int(np.searchsorted(c,.8*c[-1])+1),int(c[-1])]
    json.dump(R,open(f'/tmp/aml/m3b/r_{T}_{k}_blend.json','w'))
