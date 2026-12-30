"""Is ring recovery real? Ceiling (what a perfect tool could reach through the ring's own payments), leak check, harder starting accounts, per-ring averages."""
exec(open('caselib.py').read())
p5=pl.read_parquet('/tmp/aml/m3/pattern2b.parquet'); r2=np.random.default_rng(0)
def comp(r,a,dd):
    g=collections.defaultdict(set)
    for d,x,y in r:
        if d<=dd: g[x].add(y);g[y].add(x)
    seen={a};st=[a]
    while st:
        for z in g[st.pop()]:
            if z not in seen: seen.add(z);st.append(z)
    return seen
full={dd:[r for t,r in rings if any(x[0]==dd for x in r)] for dd in(7,8)}
G,C=.2,50
def measure(name,seedf,keep=lambda r,dd:True):
    rec=[];ceil=[];wrong=[];size=[];per=collections.defaultdict(list);miss=0;bypat=collections.defaultdict(list);tot=0
    for dd in(7,8):
        g,bad,_,act,_=D[dd]
        for a in seedf(dd):
            tot+=1;c=grow(g,a,G,C)-{a};wrong.append(len([x for x in c if x not in bad]));size.append(len(c)+1);h=0
            for i,(t,m) in enumerate(act):
                if a in m and len(m)>1 and keep(full[dd][i],dd):
                    h=1;q=len(c&m)/(len(m)-1);k=(len(comp(full[dd][i],a,dd))-1)/(len(m)-1);rec.append(q);ceil.append(k);per[(dd,i)].append(q)
            miss+=h==0
    R=dict(starts=tot,not_in_such_ring=miss,pairs=len(rec),recovered=np.mean(rec),ceiling=np.mean(ceil),of_ceiling=np.sum(rec)/np.sum(ceil),distinct_rings=len(per),recovered_avg_per_ring=np.mean([np.mean(v) for v in per.values()]),wrong_per_case=np.mean(wrong),size=np.mean(size))
    b=[np.mean(r2.choice([np.mean(v) for v in per.values()],len(per))) for _ in range(2000)];R['per_ring_95']=np.percentile(b,[2.5,97.5]).round(3).tolist()
    R={k:(round(float(v),3) if not isinstance(v,list) else v) for k,v in R.items()};res[name]=R;print(name,R,flush=True)
top=lambda dd,k=100:score.filter((pl.col('d')==dd)&(pl.col('rk')<=k))['a'].to_list()
hard=score.join(p5,on=['a','d'],how='anti').with_columns(rk=pl.col('s').rank('ordinal',descending=True).over('d'))
measure('top 100',top)
measure('top 100, rings starting 7 Sept or later (never in training)',top,lambda r,dd:min(x[0] for x in r)>=7)
measure('top 500',lambda dd:top(dd,500))
measure('harder top 100 (second pattern removed)',lambda dd:hard.filter((pl.col('d')==dd)&(pl.col('rk')<=100))['a'].to_list())
measure('every ring member active that day',lambda dd:sorted({q for r in full[dd] for x in r if x[0]==dd for q in x[1:]}))
# correct flags only vs wrong flags: what does a case look like when the starting flag is wrong?
measure('top 500, wrong flags only',lambda dd:score.filter((pl.col('d')==dd)&(pl.col('rk')<=500)&(pl.col('y')==0))['a'].to_list(),) if False else None
for t in('STACK','BIPARTITE'):
    k=[(len(comp(r,r[0][1],8)),len({q for x in r if x[0]<=8 for q in x[1:]})) for tt,r in rings if tt==t and any(x[0]==8 for x in r) and r[0][0]<=8][:6];print(t,'linked piece vs all members so far',k)
f=pl.read_parquet('/tmp/aml/m3/payments_scored.parquet').filter(pl.col('ring')>0);print('ring payments: share first-time',f['nw'].mean(),'median usd',f['usd'].median(),'share scored>.2',(f['p']>.2).mean(),'by day',f.group_by('d').agg((pl.col('p')>.2).mean()).sort('d').rows())
json.dump(res,open('results/case_checks.json','w'),indent=1)
