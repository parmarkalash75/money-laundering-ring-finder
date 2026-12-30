import json,glob,sys,re,collections,numpy as np
g=collections.defaultdict(list)
for p in sorted(glob.glob(sys.argv[1]+'/*_p?.json')): x=json.load(open(p)); g[x['name']].append(x)
for n,v in g.items():
    print(f"{n:26s} n={len(v)}",' '.join(f"{k}={np.mean([x[k] for x in v]):.4g}[{min(x[k] for x in v):.4g}-{max(x[k] for x in v):.4g}]" for k in('top100','top200','top500','top1000','checks80','rings500')),'laund',v[0]['launderers'],'trees',[t for x in v for t in x['trees']][:6])
