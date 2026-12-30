"""Sample cases for Kalash to check by hand: 5 drawn at random (fixed seed) from cases with 3 to 10 payments, plus the one false alarm."""
import json,random,polars as pl
from words import sentences,money
F=json.load(open('data/flags.json'));E=pl.read_parquet('data/case_payments.parquet');n=dict(E.group_by('case').len().rows())
ok=[f for f in F if f['truth'] and 3<=n.get(f['case'],0)<=10];S=random.Random(2026).sample(ok,5)+[f for f in F if not f['truth']];random.Random(7).shuffle(S)
print(len(ok),'eligible of',len(F));o=[];key=[]
for i,f in enumerate(S,1):
    e=E.filter(pl.col('case')==f['case']).sort('ts');o.append(f"## Case {i}: account {f['account']}, {f['day']} September\n\nReasons the system gave:\n\n"+'\n'.join('- '+s for s in sentences(f))+'\n')
    if e.height: o.append('| When | From | To | US dollars | Type |\n| --- | --- | --- | --- | --- |\n'+'\n'.join(f"| {r['ts']:%d %b %H:%M} | {r['fa']} | {r['ta']} | {money(r['usd'])} | {r['fmt']} |" for r in e.iter_rows(named=True))+'\n')
    else: o.append('No suspicious payments link this account to others.\n')
    o.append('- [ ] The reasons match the payments\n- [ ] The accounts are connected\n- [ ] I would investigate this\n');bad=e.filter(pl.col('y')==0).height
    key.append(f"| {i} | {f['rank']} | {'Laundering' if f['truth'] else 'Not laundering: a false alarm'} | {e.height-bad} of {e.height} |");print(i,f['case'],f['account'],f['truth'],e.height,'usd col',e['usd'].to_list()[:3],e.columns if i==1 else '')
o.append('## Answer key\n\n| Case | Rank that day | The flagged account | Payments shown that were laundering |\n| --- | --- | --- | --- |\n'+'\n'.join(key));open('case_check.md','w').write('\n'.join(o));print('\n'.join(o))
