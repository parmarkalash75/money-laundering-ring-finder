"""Milestone 4, step 2: start from one flagged account and grow a case along suspicious payments made up to that day.
An account joins if some chain of payments links it to the start and the product of their suspicion scores stays above the cut-off."""
import polars as pl,numpy as np,collections,heapq,json
import sys
P=pl.read_parquet(sys.argv[1] if len(sys.argv)>1 else '/tmp/aml/m3/payments_scored.parquet')
rings=[]
for ln in open('/tmp/aml/practice/c/pat.txt'):
    if ln.startswith('BEGIN'): cur=[ln.split('-',1)[1].split(':')[0].strip(),[]]
    elif ln.startswith('END'): rings.append(cur)
    elif ln[:1]=='2': p=ln.split(',');cur[1].append((int(p[0][8:10]),p[2],p[4]))
def graph(day,lo=.01):
    g=collections.defaultdict(dict)
    for a,b,p in P.filter((pl.col('d')<=day)&(pl.col('p')>=lo)).select('fa','ta','p').iter_rows():
        if p>g[a].get(b,0): g[a][b]=g[b][a]=max(p,g[b].get(a,0))
    return g
def grow(g,a,cut,cap):
    best={a:1.};done=[];h=[(-1.,a)]
    while h and len(done)<cap:
        s,x=heapq.heappop(h)
        if x in done: continue
        done.append(x)
        for b,p in g[x].items() if x in g else ():
            if -s*p>=cut and -s*p>best.get(b,0): best[b]=-s*p;heapq.heappush(h,(s*p,b))
    return set(done)
score=pl.read_parquet('/tmp/aml/m3b/s_5_1_case_focus.parquet').with_columns(rk=pl.col('s').rank('ordinal',descending=True).over('d'))
rule=pl.read_parquet('/tmp/aml/E/rule.parquet');res={}
D={}
for dd in(7,8):
    now=P.filter(pl.col('d')<=dd);bad=set(now.filter(pl.col('y')==1)['fa'])|set(now.filter(pl.col('y')==1)['ta'])
    nb=collections.defaultdict(set)
    seeds=score.filter((pl.col('d')==dd)&(pl.col('rk')<=100))['a'].to_list(); S=set(seeds)
    for a,b in now.filter(pl.col('fa').is_in(seeds)|pl.col('ta').is_in(seeds)).select('fa','ta').iter_rows():
        if a in S: nb[a].add(b)
        if b in S: nb[b].add(a)
    act=[(t,{q for x in r if x[0]<=dd for q in x[1:]}) for t,r in rings if any(x[0]==dd for x in r)]
    D[dd]=(graph(dd),bad,seeds,act,nb)
def run(name,f):
    rec=[];big=[];size=[];wrong=[];sh=[];typ=collections.defaultdict(list);whole=0;found=set();n_ring=0;any_=0
    for dd,(g,bad,seeds,act,nb) in D.items():
        for a in seeds:
            c=f(dd,a)-{a}; size.append(len(c)+1); w=len([x for x in c if x not in bad]); wrong.append(w)
            if c: sh.append(1-w/len(c))
            hit=0
            for i,(t,m) in enumerate(act):
                if a in m and len(m)>1:
                    q=len(c&m)/(len(m)-1);rec.append(q);typ[t].append(q);hit=1;whole+=q==1
                    if len(m)>=5: big.append(q)
            any_+=hit
    r=dict(seeds_in_active_ring=any_,pairs=len(rec),members_recovered=np.mean(rec),members_recovered_rings5plus=np.mean(big),pairs5=len(big),whole_ring=whole/len(rec),median_size=float(np.median(size)),mean_size=np.mean(size),wrong_per_case=np.mean(wrong),share_laundering=np.mean(sh),by_shape={k:[round(float(np.mean(v)),2),len(v)] for k,v in typ.items()})
    res[name]={k:(round(float(v),3) if not isinstance(v,dict) else v) for k,v in r.items()};print(name,res[name],flush=True)
rec=[];w=[];sz=[];per=collections.defaultdict(list);bys=collections.defaultdict(list)
for dd,(g,bad,seeds,act,_) in D.items():
    for a in seeds:
        c=grow(g,a,.2,50)-{a};w.append(len([x for x in c if x not in bad]));sz.append(len(c)+1)
        for i,(t,m) in enumerate(act):
            if a in m and len(m)>1: q=len(c&m)/(len(m)-1);rec.append(q);per[(dd,i)].append(q)
print('rings from new top 100: recovered',round(np.mean(rec),3),'per ring',round(np.mean([np.mean(v) for v in per.values()]),3),'wrong/case',np.mean(w),'size',np.mean(sz),'ring-days',len(per))
