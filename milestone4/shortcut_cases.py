"""How much of ring recovery comes from payment type and amount? Same measure, starting from the top 100, for one scored-payments file, or for a no-model rule."""
import sys;name=sys.argv[2]
exec(open('caselib.py').read())
if name.startswith('rule'):
    import duckdb
    lo,hi=(0,1e18) if name=='rule_first_ACH' else (5000,20000)
    t=duckdb.sql("select id from (select row_number() over() id,* from '/tmp/aml/practice/t.parquet') where fmt='ACH'").pl()['id']
    P=P.with_columns(p=pl.when((pl.col('nw')==1)&pl.col('id').is_in(t.implode())&pl.col('usd').is_between(lo,hi)).then(1.).otherwise(0.))
    for dd in(7,8): D[dd]=(graph(dd),*D[dd][1:])
for cut in((.5,) if name.startswith('rule') else (.7,.5,.3,.2,.1)):
    rec=[];w=[];sz=[]
    for dd,(g,bad,seeds,act,_) in D.items():
        for a in seeds:
            c=grow(g,a,cut,50)-{a};w.append(len([x for x in c if x not in bad]));sz.append(len(c)+1)
            rec+=[len(c&m)/(len(m)-1) for t,m in act if a in m and len(m)>1]
    print(f'{name:18s} cut {cut} recovered {np.mean(rec):.3f} wrong/case {np.mean(w):.2f} size {np.mean(sz):.1f}',flush=True)
