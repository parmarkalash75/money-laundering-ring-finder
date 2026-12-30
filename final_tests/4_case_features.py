"""Per account and day, from payment suspicion scores up to that day: how suspicious its payments are, and the case that grows from it."""
import sys
import os;B=os.environ["AML_DIR"];END=int(os.environ["LAST_DAY"])  # work folder; last day included
import polars as pl,collections,heapq
T=int(sys.argv[1]);P=pl.read_parquet(f'{B}/pay_{T}.parquet');out=[];cs=[]
for dd in range(2,T+4):
    if dd>END: break
    now=P.filter(pl.col('d')==dd);old=P.filter(pl.col('d')<dd)
    def ag(x,s): return x.group_by(s).agg(pl.col('p').max().alias('mx'),pl.col('p').sum().alias('sm'),(pl.col('p')>.2).sum().alias('n')).rename({s:'a'})
    acc=pl.concat([now.select(a='fa'),now.select(a='ta')]).unique()
    for n,x,s in(('to',now,'fa'),('ti',now,'ta'),('ho',old,'fa'),('hi',old,'ta')): acc=acc.join(ag(x,s).rename({'mx':n+'_mx','sm':n+'_sm','n':n+'_n'}),on='a',how='left')
    out.append(acc.with_columns(d=pl.lit(dd,pl.Int64)))
    g=collections.defaultdict(dict)
    for a,b,p,e in P.filter((pl.col('d')<=dd)&(pl.col('p')>=.05)).select('fa','ta','p','d').iter_rows():
        for u,v in((a,b),(b,a)):
            o=g[u].get(v); 
            if o is None or p>o[0]: g[u][v]=(p,e)
    for a in set(now.filter(pl.col('p')>=.05)['fa'])|set(now.filter(pl.col('p')>=.05)['ta']):
        best={a:1.};done={};h=[(-1.,a)]
        while h and len(done)<50:
            s,x=heapq.heappop(h)
            if x in done: continue
            done[x]=-s
            for b,(p,e) in g[x].items():
                if -s*p>=.1 and -s*p>best.get(b,0): best[b]=-s*p;heapq.heappush(h,(s*p,b))
        ed=[(p,e) for u in done for v,(p,e) in g[u].items() if v in done and u<v]
        cs.append((a,dd,len(done),sum(done.values())-1,len(ed),sum(p for p,_ in ed)/max(len(ed),1),dd-min([e for _,e in ed],default=dd),sum(e==dd for _,e in ed)))
o=pl.concat(out).join(pl.DataFrame(cs,schema=['a','d','c_size','c_weight','c_edges','c_meanp','c_span','c_today'],orient='row'),on=['a','d'],how='left')
o.write_parquet(f'{B}/cf_{T}.parquet');print(T,o.shape)
