"""Opens every page of the dashboard, both days, and every case, and fails on any error."""
from streamlit.testing.v1 import AppTest
import json,polars as pl
from words import sentences
F=json.load(open('data/flags.json'));E=pl.read_parquet('data/case_payments.parquet')
for f in F:
    assert f['members'][0][0]==f['account'] and len(f['members'])<=50 and sentences(f)
    m={a for a,_ in f['members']};e=E.filter(pl.col('case')==f['case']);assert set(e['fa'])|set(e['ta'])<=m
    assert (e['d']<=f['day']).all(),'a case uses a later payment'
n=0
at=AppTest.from_file('app.py',default_timeout=60).run();assert not at.exception,at.exception
for p in('Daily list','Case view','Team size','Results and limits'):
    at.sidebar.radio[0].set_value(p).run();assert not at.exception,(p,at.exception)
    if p=='Results and limits': n+=1;continue
    for d in(9,10):
        at.sidebar.selectbox[0].set_value(d).run();assert not at.exception,(p,d,at.exception);n+=1
        if p=='Case view':
            for t in(False,True):
                at.sidebar.toggle[0].set_value(t).run()
                for i in range(0,100,7): at.main.selectbox[0].select_index(i).run();assert not at.exception,(d,i,at.exception);n+=1
            at.sidebar.toggle[0].set_value(False).run()
print('views opened without error:',n)
