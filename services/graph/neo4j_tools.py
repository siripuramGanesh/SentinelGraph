import os
from typing import List, Dict, Any
from neo4j import GraphDatabase

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "neo4jpassword")

def get_driver():
    return GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def upsert_relation(person: str, org: str, rel: str="ASSOCIATED_WITH", source: str="", url: str="", date: str=""):
    cypher = '''
    MERGE (p:Person {name: $person})
    MERGE (o:Org {name: $org})
    MERGE (p)-[r:ASSOCIATED_WITH]->(o)
    SET r.source=$source, r.url=$url, r.date=$date
    '''
    with get_driver().session() as sess:
        sess.run(cypher, person=person, org=org, source=source, url=url, date=date)

def generate_cypher(question: str) -> str:
    q = question.lower()
    # naive patterns; replace with LLM prompt few-shots
    if "connections" in q or "network" in q:
        return "MATCH (a)-[r]->(b) RETURN a,r,b LIMIT 10"
    if "between" in q:
        # try extract simple 'between X and Y'
        import re
        m = re.search(r"between\s+(.*?)\s+and\s+(.*)", q)
        if m:
            a, b = m.group(1).strip(), m.group(2).strip()
            return f"MATCH (a {{name:'{a}'}})-[r]-(b {{name:'{b}'}}) RETURN a,r,b LIMIT 10"
    return "MATCH (a)-[r]->(b) RETURN a,r,b LIMIT 5"

def graph_query(question: str) -> List[Dict[str, Any]]:
    cypher = generate_cypher(question)
    with get_driver().session() as sess:
        res = sess.run(cypher)
        out = []
        for rec in res:
            a = rec.get("a")
            b = rec.get("b")
            r = rec.get("r")
            out.append({
                "nodes": [a.get("name") if a else "A", b.get("name") if b else "B"],
                "relation": r.type if hasattr(r, "type") else "RELATED",
                "date": r.get("date") if hasattr(r,"get") else None,
                "source": r.get("source") if hasattr(r,"get") else None,
                "url": r.get("url") if hasattr(r,"get") else None
            })
        return out or [{"nodes":["A","B"],"relation":"RELATED","source":"(empty graph)"}]
