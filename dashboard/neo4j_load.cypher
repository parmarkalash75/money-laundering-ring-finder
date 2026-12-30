// Load the flagged cases into Neo4j. Put both CSV files in the import folder first (Neo4j Desktop), or use the Aura import tool.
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
