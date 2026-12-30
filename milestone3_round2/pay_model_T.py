"""Milestone 4, step 1: score every payment for laundering, so a case can grow along suspicious payments.
Trained on payments of 2-5 Sept, stopped on 6 Sept. Payments on training days are scored by models that never saw them:
all payments of one known ring share a group, so no model scores a ring it was trained on. Features use only payments up to that payment's day."""
import sys,duckdb,polars as pl,numpy as np,xgboost as xgb,hashlib,json
c=duckdb.connect();c.execute("set threads=2")
SRC="'/tmp/aml/practice/t.parquet'"
c.execute(f"create table r0 as select row_number() over() id,*,day(ts) d from {SRC} where ts<'2022-09-09'")
c.execute("""create table fx as select k.d kd,pc cur,median(ar/ap) r from r0 join (select distinct d from r0) k on r0.d<=k.d where rc='US Dollar' and pc<>rc and ap>1 group by all
 union all select k.d,'Bitcoin',median(case when pc='Bitcoin' then ar/ap else ap/ar end) from r0 join (select distinct d from r0) k on r0.d<=k.d where (pc='Bitcoin' and rc='US Dollar' and ar>1) or (pc='US Dollar' and rc='Bitcoin' and ap>1) group by 1
 union all select distinct d,'US Dollar',1 from r0""")
c.execute("create table e as select id,ts,d,fa,ta,fmt,pc,rc,fb,tb,ap*fx.r usd,y,row_number() over(partition by fa,ta order by ts,fmt,id) k from r0 join fx on pc=cur and d=kd where fa<>ta")
S="nout,nin,uout,uin,fo_n,fi_n,h_nout,h_nin,h_days,f_1_ACH,f_0_ACH,fo,fi".split(',')
sel=lambda p:','.join(f'{p}.{x} {p}_{x}' for x in S)
q=c.sql(f"""select e.id,e.ts,e.d,e.fa,e.ta,e.y,e.usd,(k=1)::int nw,least(k,50) k,hour(e.ts) h,(fb<>tb)::int xb,(pc<>rc)::int xc,{','.join(f"(fmt='{f}')::int m{i}" for i,f in enumerate(['ACH','Cheque','Credit Card','Cash','Bitcoin','Wire','Reinvestment']))},
 {sel('s')},{sel('t')} from e join '/tmp/aml/E/f.parquet' s on s.a=e.fa and s.d=e.d join '/tmp/aml/E/f.parquet' t on t.a=e.ta and t.d=e.d order by e.id""").pl()
# ring label for each listed laundering payment, matched on minute, sender, receiver
ring={};n=0
for ln in open('/tmp/aml/practice/c/pat.txt'):
    if ln.startswith('BEGIN'): n+=1
    elif ln[:1]=='2': p=ln.split(',');ring[(p[0],p[2],p[4])]=n
key=list(zip(q['ts'].dt.strftime('%Y/%m/%d %H:%M').to_list(),q['fa'].to_list(),q['ta'].to_list())) if False else None
y=q['y'].to_numpy();d=q['d'].to_numpy()
grp=np.array([int(hashlib.md5(a.encode()).hexdigest()[:8],16)%4 for a in q['fa'].to_list()])
ix=np.flatnonzero(y==1);sub=q[ix];rid=np.zeros(len(y),int);m=0
for i,t,a,b in zip(ix,sub['ts'].dt.strftime('%Y/%m/%d %H:%M').to_list(),sub['fa'].to_list(),sub['ta'].to_list()):
    z=ring.get((t,a,b));
    if z: rid[i]=z;grp[i]=z%4;m+=1
print('payments',len(y),'laundering',y.sum(),'matched to rings',m,'of',len(ring))
mode='full';T=int(sys.argv[1])  # T = last training day; T+1 decides when to stop; later days are only scored
hide={'full':[],'notype':['m0','m1','m2','m3','m4','m5','m6','xc','s_f_1_ACH','s_f_0_ACH','t_f_1_ACH','t_f_0_ACH'],'noamount':['usd','s_uout','s_uin','t_uout','t_uin']}
hide['notype_noamount']=hide['notype']+hide['noamount']
L=[x for x in q.columns if x not in('id','ts','d','fa','ta','y',*hide[mode])];X=q.select(L).cast(pl.Float32).to_numpy()
r=np.random.default_rng(1);tr=(d>=2)&(d<=T)&((y==1)|(r.random(len(y))<.1));va=(d==T+1)&((y==1)|(r.random(len(y))<.3))
def fit(mask,seed):
    mo=xgb.XGBClassifier(n_estimators=400,max_depth=6,learning_rate=.1,subsample=.8,colsample_bytree=.6,min_child_weight=5,eval_metric='aucpr',early_stopping_rounds=20,random_state=seed,n_jobs=2)
    return mo.fit(X[mask],y[mask],eval_set=[(X[va],y[va])],verbose=False)
s=np.zeros(len(y),'f4');full=fit(tr,0);q6=(d>T)|(d==1);s[q6]=full.predict_proba(X[q6])[:,1]
for g in range(4):
    mo=fit(tr&(grp!=g),g);k=(d>=2)&(d<=T)&(grp==g);s[k]=mo.predict_proba(X[k])[:,1]
from sklearn.metrics import average_precision_score as ap
for dd in range(1,9): print(dd,'average precision',round(ap(y[d==dd],s[d==dd]),3))
q.select('id','d','fa','ta','y','usd','nw').with_columns(p=pl.Series(s),ring=pl.Series(rid)).filter(pl.col('d')<=T+3).write_parquet(f'/tmp/aml/m3b/pay_{T}.parquet')
print(sorted(zip(full.feature_importances_.round(3).tolist(),L),reverse=True)[:8])
