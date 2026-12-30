"""Compare a rebuilt final test 1 with the reported results, number by number."""
import json,sys
new,old=json.load(open(sys.argv[1])),json.load(open(sys.argv[2]));bad=[];n=0
def walk(a,b,p=''):
    global n
    if isinstance(b,dict):
        for k in b: walk(a.get(k) if isinstance(a,dict) else None,b[k],p+'/'+k)
    elif isinstance(b,list) and a is not None and len(a)==len(b):
        for i,(x,y) in enumerate(zip(a,b)): walk(x,y,f'{p}/{i}')
    else:
        n+=1
        if a!=b: bad.append((p,b,a))
walk(new,old)
for v,t in(('simple','No network'),('network','First network model'),('case_focus','Final model')):
    print(f"{t:20s} top 100: main {new[v]['main']['top100']:.1f}, harder {new[v]['harder']['top100']:.1f}; checks for 80%: {new[v]['main']['checks80']:,.0f}")
print(f'{n-len(bad)} of {n} reported numbers are identical')
for p,o,a in bad[:20]: print('  different:',p,'reported',o,'rebuilt',a)
print('Small differences can come from another processor or operating system.' if bad else 'Exact match.')
