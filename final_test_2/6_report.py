"""Scores every version the same way, and measures cases. Averages over 5 random picks and the two days."""
import sys,os,json,heapq,collections,polars as pl,numpy as np
m,T=sys.argv[1],int(sys.argv[2]);SD=[int(x) for x in sys.argv[3].split(',')];B=os.environ['AML_DIR'];K=(100,200,400,500,1000)
p5=pl.read_parquet(B+'/pattern2b.parquet').with_columns(p5=pl.lit(True));f=pl.read_parquet(B+'/f.parquet').filter(pl.col('d').is_in(SD))
base=f.join(pl.read_parquet(B+'/rule.parquet'),on=['a','d'],how='anti',maintain_order='left').join(p5,on=['a','d'],how='left',maintain_order='left').select('a','d','y',p5=pl.col('p5').fill_null(False),hub=pl.col('fo3')>192,busy=(pl.col('nout')+pl.col('nin')).cast(pl.Float64))
rule=f.join(pl.read_parquet(B+'/rule.parquet'),on=['a','d'],how='semi');out={'written_rule':{'flags':rule.height,'right':int(rule['y'].sum())}}
rings=[]
for ln in open(B+'/pat.txt'):
    if ln.startswith('BEGIN'): cur=[ln.split('-',1)[1].split(':')[0].strip(),[]]
    elif ln.startswith('END'): rings.append(cur)
    elif ln[:1]=='2': q=ln.split(',');cur[1].append((int(q[0][8:10]),q[2],q[4]))
act={dd:[(t,{q for x in r if x[0]<=dd for q in x[1:]}) for t,r in rings if any(x[0]==dd for x in r)] for dd in SD}
y=base['y'].to_numpy();d=base['d'].to_numpy();a=base['a'].to_numpy();hard=~base['p5'].to_numpy();hub=base['hub'].to_numpy();sets={'main':np.ones(len(y),bool),'harder':hard,'hardest':hard&~hub}
def ev(s):
    R={}
    for n,k in sets.items():
        r=[]
        for dd in SD:
            q=np.flatnonzero((d==dd)&k);o=q[np.argsort(-s[q],kind='stable')];cs=np.cumsum(y[o]);r.append([cs[j-1] for j in K]+[np.searchsorted(cs,z*cs[-1])+1 for z in(.5,.8)]+[sum(bool(set(a[o[:j]])&z) for _,z in act[dd])/len(act[dd]) for j in(100,500)])
        R[n]=dict(zip([*(f'top{k}' for k in K),'checks50','checks80','rings100','rings500'],np.mean(r,0).round(3).tolist()))
    return R
S={'busiest accounts':[base['busy'].to_numpy()]}
for v in('simple','network','case_focus'):
    S[v]=[]
    for k in range(1,6):
        x=pl.read_parquet(f'{B}/s_{T}_{k}_{v}.parquet');assert (x['a'].to_numpy()==a).all();S[v].append(x['s'].to_numpy())
for v,ss in S.items():
    E=[ev(s) for s in ss];out[v]={n:{k:round(float(np.mean([e[n][k] for e in E])),3) for k in E[0][n]} for n in sets};out[v]['top100_each_pick']={n:[e[n]['top100'] for e in E] for n in sets};print(v,out[v],flush=True)
r=np.random.default_rng(0);bo={}   # 95% ranges, resampling accounts, pick 1
for n,k in sets.items():
    G=[]
    for _ in range(300):
        t=[0,0,0]
        for dd in SD:
            q=np.flatnonzero((d==dd)&k);q=q[r.integers(0,len(q),len(q))]
            for i,v in enumerate(('simple','network','case_focus')): t[i]+=y[q][np.argpartition(-S[v][0][q],100)[:100]].sum()/2
        G.append([t[2],t[2]-t[0]])
    bo[n]=dict(zip(('top100','gain_over_no_network'),np.percentile(G,[2.5,97.5],axis=0).T.tolist()))
out['ranges95_pick1']=bo;print(bo)
P=pl.read_parquet(f'{B}/pay_{T}.parquet');C=[]
for dd in SD:
    now=P.filter(pl.col('d')<=dd);b=now.filter(pl.col('y')==1);bad=set(b['fa'])|set(b['ta']);g=collections.defaultdict(dict)
    for u,v,p in now.filter(pl.col('p')>=.01).select('fa','ta','p').iter_rows():
        if p>g[u].get(v,0): g[u][v]=g[v][u]=p
    q=np.flatnonzero(d==dd);seeds=a[q[np.argsort(-S['case_focus'][0][q],kind='stable')[:100]]]
    for s0 in seeds:
        best={s0:1.};done=[];h=[(-1.,s0)]
        while h and len(done)<50:
            s,x=heapq.heappop(h)
            if x in done: continue
            done.append(x)
            for z,p in g[x].items():
                if -s*p>=.2 and -s*p>best.get(z,0): best[z]=-s*p;heapq.heappush(h,(s*p,z))
        c=set(done)-{s0};C.append((len([x for x in c if x not in bad]),len(c)+1,[(dd,i,len(c&z)/(len(z)-1)) for i,(t,z) in enumerate(act[dd]) if s0 in z and len(z)>1]))
rec=[x for c in C for x in c[2]];per=collections.defaultdict(list);[per[x[:2]].append(x[2]) for x in rec];pr=np.array([np.mean(v) for v in per.values()])
out['cases']=dict(recovered=round(float(np.mean([x[2] for x in rec])),3),recovered_per_ring=round(float(pr.mean()),3),per_ring_95=np.percentile([r.choice(pr,len(pr)).mean() for _ in range(2000)],[2.5,97.5]).round(3).tolist(),wrong_per_case=float(np.mean([c[0] for c in C])),size=float(np.mean([c[1] for c in C])),starts_not_in_active_ring=sum(not c[2] for c in C));print(out['cases'])
json.dump(out,open(f'results/{m}.json','w'),indent=1)
if m=='final2': open('results/FINAL2_DONE','w').write('run once\n')
