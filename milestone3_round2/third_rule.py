exec(open('shortcut_scan.py').read().split("# wide resampling")[0].replace("print(","(lambda *a:None)("))
best=max(((y[l==k].mean(),k) for k in np.unique(l) if (l==k).sum()>=20))[1];i=np.flatnonzero(l==best)[0]
T=m.tree_
for n in m.decision_path(X[i:i+1]).indices:
    if T.feature[n]>=0: print(raw[T.feature[n]],'<=' if X[i,T.feature[n]]<=T.threshold[n] else '>',round(float(T.threshold[n]),2))
g=te.filter(pl.Series(l==best));print(g.select('a','d','y','nin','nout','new_in_ach','new_out_ach','p_acho_max','p_achi_max','p_nout_max','h_uin').head(12))
s=pl.read_parquet('/tmp/aml/m3b/s_5_1_case_focus.parquet').filter(~pl.col('p5')).with_columns(rk=pl.col('s').rank('ordinal',descending=True).over('d'))
print('in harder top 100:',s.filter(pl.col('rk')<=100).join(g.select('a','d'),on=['a','d'],how='semi').height,'of 200')
print('same rule on training days:',tr.filter(pl.Series(m.apply(tr[raw].cast(pl.Float64).fill_null(-1).to_numpy())==best)).select(pl.len(),pl.col('y').sum()).row(0))
