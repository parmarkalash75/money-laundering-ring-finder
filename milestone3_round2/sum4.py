import json,glob,numpy as np,collections,sys
g=collections.defaultdict(list)
for p in glob.glob('/tmp/aml/m3b/r_*.json'):
    x=json.load(open(p))
    for k,v in x.items():
        if '_' in k: g[('dev 5-6' if x['T']<5 else 'check 7-8',x['v'],k.split('_')[0])].append(v)
for k in sorted(g): a=np.array(g[k]);print(k,len(a),'top100/200/500/1000/c80/total',a.mean(0).round(1).tolist())
