"""Milestone 6: reasons for each flag (SHAP) and the case around it, for the daily top 100 of final test 1.
Retrains random pick 1 of the frozen method and first proves that it gives the stored final-test scores. usage: 1_reasons.py T DAYS"""
import sys,os;B=os.environ["AML_DIR"];sys.argv=[sys.argv[0],*sys.argv[1:]]
import json,heapq,collections,polars as pl,numpy as np,xgboost as xgb,duckdb
T=int(sys.argv[1]);SD=[int(x) for x in sys.argv[2].split(',')];T0=2
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','final_test_2','5_rank.py')).read()
# reuse the frozen code up to the final model, so nothing is re-typed
head=src[:src.index("t,v=tr[~p5[tr]]")].replace("pick==0","False").replace("save('simple',three(list(range(L.index('fo'))),tr,va));save('network',three(list(range(L.index('gs')+1)),tr,va))","")
argv=sys.argv;sys.argv=['x',str(T),'1',','.join(map(str,SD)),'2'];exec(head);sys.argv=argv
t,v=tr[~p5[tr]],va[~p5[va]];X,Xv=get(t),get(v);models=[fit(X,y[t],Xv,y[v],sd) for sd in(0,1,2)];s=sum(pred(m,te,get) for m in models)
old=pl.read_parquet(f'{B}/s_{T}_1_case_focus.parquet');assert old['a'].equals(f[te]['a']);gap=float(np.abs(old['s'].to_numpy()-s).max());print('largest gap to stored scores',gap);assert gap<1e-6
names=L+['first_look']+['partner_max','partner_sum','partner_avg','partner_new_max','partner_count']+PAY+CASE
G={}
for n in names:
    G[n]=('Its payments look suspicious' if n in PAY else 'A suspicious group has formed around it' if n in CASE else 'Its partners look suspicious' if n.startswith(('partner_','p_','pn_')) else
      'Money moved with first-time partners' if n.startswith(('new_','pass_')) or n in('fo_n','fi_n','i_new','o_new') else 'Its past activity' if n.startswith('h_') else 'Payment types used' if n.startswith('f_') or 'ach' in n else
      'Overall pattern of the account' if n=='first_look' else 'Its position in the network' if n in('fo','fi','fo3','fi3','fobk','fibk','o_fo','o_fi','i_fo','i_fi','c2','c3','sg','gs') else 'Size and timing of its payments')
P=pl.read_parquet(f'{B}/pay_{T}.parquet');con=duckdb.connect();con.execute("set threads=2")
raw=con.sql(f"select row_number() over() id,ts,fmt,ap,pc,fb,tb from '{B}/t.parquet'")
flags=[];cases=[]
D=d[te];A=f[te]['a'].to_numpy();Y=y[te];H=p5[te]
for dd in SD:
    q=np.flatnonzero(D==dd);o=q[np.argsort(-s[q],kind='stable')[:100]];XX=get(te[o]);C=sum(m.get_booster().predict(xgb.DMatrix(XX),pred_contribs=True)[:,:-1] for m in models)/3
    now=P.filter(pl.col('d')<=dd);g=collections.defaultdict(dict)
    for a_,b_,p_ in now.filter(pl.col('p')>=.01).select('fa','ta','p').iter_rows():
        if p_>g[a_].get(b_,0): g[a_][b_]=g[b_][a_]=p_
    for rk,(i,c,x) in enumerate(zip(o,C,XX),1):
        gr=collections.Counter()
        for n,z in zip(names,c): gr[G[n]]+=float(z)
        fv=dict(zip(names,map(float,x)));best={A[i]:1.};done={};h=[(-1.,A[i])]
        while h and len(done)<50:
            w,u=heapq.heappop(h)
            if u in done: continue
            done[u]=-w
            for z,p_ in g[u].items():
                if -w*p_>=.2 and -w*p_>best.get(z,0): best[z]=-w*p_;heapq.heappush(h,(w*p_,z))
        cid=f'{dd:02d}-{rk:03d}'
        facts={k:fv[k] for k in('new_in_ach','new_out_ach','new_in_max','new_out_max','fi_n','fo_n','nin','nout','uin','uout','h_days','to_n','ti_n','hi_n','ho_n','c_size','partner_count','p_acho_max') if fv[k]==fv[k]}
        flags.append(dict(case=cid,day=dd,rank=rk,account=A[i],score=float(s[i])/3,second_pattern=bool(H[i]),reasons=[[k,round(z,3)] for k,z in gr.most_common(4) if z>0],facts=facts,truth=int(Y[i])))
        m=set(done);e=now.filter(pl.col('fa').is_in(list(m))&pl.col('ta').is_in(list(m))&(pl.col('p')>=.01))
        cases.append(e.select('id','d','fa','ta','usd','p','nw','y','ring').with_columns(case=pl.lit(cid)));
        if len(m)==1: pass
        flags[-1]['members']=[[u,round(z,3)] for u,z in done.items()]
e=pl.concat(cases);con.register('e',e.to_arrow())
e=con.sql(f"select e.*,r.ts,r.fmt from e join (select row_number() over() id,ts,fmt from '{B}/t.parquet') r using(id) order by e.\"case\",r.ts").pl();e.write_parquet('data/case_payments.parquet');json.dump(flags,open('data/flags.json','w'))
print('flags',len(flags),'case payments',e.height,'right',sum(x['truth'] for x in flags))
