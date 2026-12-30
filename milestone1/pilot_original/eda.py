import polars as pl, time
t=pl.read_csv('/tmp/aml/a/t.csv',schema_overrides={'From Bank':pl.Utf8,'To Bank':pl.Utf8,'Account':pl.Utf8,'Account_duplicated_0':pl.Utf8})
t.columns=['ts','fb','fa','tb','ta','ar','rc','ap','pc','fmt','y']
t=t.with_columns(pl.col('ts').str.to_datetime('%Y/%m/%d %H:%M'))
t=t.with_columns(day=pl.col('ts').dt.date())
t.write_parquet('/tmp/aml/t.parquet')
pl.Config.set_tbl_rows(40)
print(t.height,t['y'].sum(),t.is_duplicated().sum())
print(t.group_by('day').agg(pl.len(),pl.col('y').sum(),(pl.col('y').mean()*100).alias('pct')).sort('day'))
print(t.group_by('fmt').agg(pl.len(),pl.col('y').sum(),(pl.col('y').mean()*100).alias('pct')).sort('pct'))
print('self',t.filter(pl.col('fa')==pl.col('ta')).select(pl.len(),pl.col('y').sum()))
a=pl.concat([t.select(a='fa',y='y',day='day'),t.select(a='ta',y='y',day='day')])
g=a.group_by('a').agg(pl.len(),pl.col('y').sum()); print('accts',g.height,'laund accts',(g['y']>0).sum())
print('acct ids at >1 bank',t.select(a='fa',b='fb').unique().group_by('a').len().filter(pl.col('len')>1).height)
gd=a.group_by('day','a').agg(pl.col('y').max()); print(gd.group_by('day').agg(pl.len(),pl.col('y').sum()).sort('day'))
# split boundaries
s=t.sort('ts'); n=s.height
for f in (.6,.8): print(f,s['ts'][int(n*f)])
te=s[int(n*.8):]; print('test',te.height,te['y'].sum(),'after 10 Sep',te.filter(pl.col('ts')>=pl.datetime(2022,9,11)).select(pl.len(),pl.col('y').sum()))
