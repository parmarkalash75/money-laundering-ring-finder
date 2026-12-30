"""Average the two practice days for each run and set them beside the pilot's published numbers."""
import ast,re,sys,json
b=sys.argv[1]; out={}
def load(p):
    return {m[1]:ast.literal_eval(m[2]) for l in open(p) if (m:=re.match(r'(\w+)\s+(\[\(\[.*)',l))}
for r in 'ABCD':
    x=load(f'{b}/{r}/ev3.txt'); out[r]={}
    for v,(p,q) in x.items():
        o=dict(zip(('top50','top100','top200','top500','top1000'),[(i+j)/2 for i,j in zip(p[0],q[0])]))
        o['checks80']=(p[2][2]+q[2][2])/2; o['rings100']=round((p[3][0]+q[3][0])/(p[4]+q[4]),3); o['rings500']=round((p[3][1]+q[3][1])/(p[4]+q[4]),3); out[r][v]=o
for v in ('rule_txns','simple','net','simple_nofmt','net_nofmt'):
    for r in 'ABCD': print(f'{v:13s}{r}',out[r][v])
for r in 'ABCD': print(r,'fewer checks for 80%:',round(1-out[r]['net']['checks80']/out[r]['simple']['checks80'],3),[l.strip() for l in open(f'{b}/{r}/ev3.txt') if l.startswith(('net simple','net_nofmt simple'))])
json.dump(out,open('results/04_all_runs.json','w'),indent=1)
