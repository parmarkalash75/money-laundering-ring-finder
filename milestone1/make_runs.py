"""Create one folder of scripts per run. Every change from the pilot is made here, so it can be read in one place.
A,B: pilot as written (only the folder path changes). C: fixed row order. D: C plus currency rates learned only from past days."""
import pathlib,sys
base=pathlib.Path(sys.argv[1])
def sub(s,a,b):
    assert s.count(a)==1,(s.count(a),a); return s.replace(a,b)
for run in 'ABCD':
    d=base/run; (d/'c').mkdir(parents=True,exist_ok=True)
    (d/'c/pat.txt').write_text((base/'practice/c/pat.txt').read_text())
    if not (d/'t.parquet').exists(): (d/'t.parquet').symlink_to(base/'practice/t.parquet')
    for f in pathlib.Path('pilot_original').glob('*.py'):
        s=f.read_text()
        if f.name=='feat.py' and run in 'CD':
            s=sub(s,"any_value(fb) fb,any_value(tb) tb","min(fb) fb,min(tb) tb")
            s=sub(s,"join cyc using(a,d)) to","join cyc using(a,d) order by d,a) to")
        if f.name=='feat.py' and run=='D':
            i=s.index('c.execute("""create table fx as'); j=s.index('c.execute("create table e as')
            s=s[:i]+'''# FIX: the rate used on day k is learned only from conversions on days up to k
c.execute("""create table fx as select k.d kd, pc cur, median(ar/ap) r from r join (select distinct day(ts) d from r) k on day(ts)<=k.d
 where rc='US Dollar' and pc<>rc and ap>1 group by all""")
c.execute("""insert into fx select distinct day(ts),'US Dollar',1 from r""")
print('rates per day',c.sql("select kd,count(*) from fx group by 1 order by 1").fetchall())
c.execute("""create table t as select row_number() over() id, ts, day(ts) d, fa,ta,fb,tb, ap*coalesce(fx.r,1) usd, fmt, pc,rc, y from r left join fx on pc=cur and day(ts)=kd""")
'''+s[j:]
        (d/f.name).write_text(s.replace('/tmp/aml/',f'{d}/'))
