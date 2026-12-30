"""Writes the flagged cases as two small CSV files and a Cypher script that loads them into Neo4j."""
import json,polars as pl
F=json.load(open('data/flags.json'));e=pl.read_parquet('data/case_payments.parquet')
flag={(f['account'],f['case']) for f in F}
pl.DataFrame([dict(case=f['case'],account=a,closeness=c,flagged=(a==f['account'])) for f in F for a,c in f['members']]).write_csv('data/neo4j_members.csv')
e.select('case','id','fa','ta',pl.col('usd').round(2),pl.col('p').round(3),'fmt',pl.col('ts').dt.strftime('%Y-%m-%dT%H:%M:%S')).unique(subset=['case','id'],keep='first',maintain_order=True).write_csv('data/neo4j_payments.csv')
open('neo4j_load.cypher','w').write("""// Load the flagged cases into Neo4j. Put both CSV files in the import folder first (Neo4j Desktop), or use the Aura import tool.
CREATE CONSTRAINT account_id IF NOT EXISTS FOR (a:Account) REQUIRE a.id IS UNIQUE;
CREATE CONSTRAINT case_id IF NOT EXISTS FOR (c:Case) REQUIRE c.id IS UNIQUE;
LOAD CSV WITH HEADERS FROM 'file:///neo4j_members.csv' AS r
MERGE (a:Account {id:r.account}) MERGE (c:Case {id:r.case})
MERGE (a)-[m:IN_CASE]->(c) SET m.closeness=toFloat(r.closeness), m.flagged=(r.flagged='true');
LOAD CSV WITH HEADERS FROM 'file:///neo4j_payments.csv' AS r
MATCH (x:Account {id:r.fa}),(y:Account {id:r.ta})
MERGE (x)-[p:PAID {id:toInteger(r.id)}]->(y)
SET p.usd=toFloat(r.usd), p.suspicion=toFloat(r.p), p.type=r.fmt, p.at=datetime(r.ts);
// See one case:
// MATCH (a:Account)-[:IN_CASE]->(c:Case {id:'09-001'}) MATCH (a)-[p:PAID]->(b:Account)-[:IN_CASE]->(c) RETURN a,p,b;
// Accounts that turn up in more than one case:
// MATCH (a:Account)-[:IN_CASE]->(c:Case) WITH a,count(c) n WHERE n>1 RETURN a.id,n ORDER BY n DESC LIMIT 20;
""")
