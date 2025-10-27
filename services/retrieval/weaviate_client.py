import os
from typing import List, Dict, Any, Optional
import weaviate

WEAVIATE_URL = os.getenv("WEAVIATE_URL", "http://localhost:8081")
CLASS_NAME = os.getenv("WEAVIATE_CLASS", "DocChunk")

def vec_client():
    return weaviate.Client(WEAVIATE_URL)

def ensure_class(client):
    schema = client.schema.get()
    if not any(c["class"] == CLASS_NAME for c in schema.get("classes", [])):
        client.schema.create_class({
            "class": CLASS_NAME,
            "vectorizer": "text2vec-openai",  # placeholder; replace with transformers or inference service
            "properties": [
                {"name":"text","dataType":["text"]},
                {"name":"source","dataType":["text"]},
                {"name":"url","dataType":["text"]},
                {"name":"entities","dataType":["text[]"]},
                {"name":"topics","dataType":["text[]"]},
                {"name":"date","dataType":["date"]},
                {"name":"jurisdiction","dataType":["text"]}
            ]
        })

def upsert_chunks(client, chunks: List[Dict[str, Any]]):
    with client.batch as b:
        b.batch_size = 50
        for ch in chunks:
            b.add_data_object({
                "text": ch.get("text") or ch.get("clean_text") or "",
                "source": ch.get("source",""),
                "url": ch.get("url",""),
                "entities": ch.get("entities", []),
                "topics": ch.get("topics", []),
                "jurisdiction": ch.get("jurisdiction","")
            }, CLASS_NAME)

def dense_search(client, query: str, filters: Optional[Dict[str, Any]]=None, k: int=50):
    where = None
    if filters:
        # very simple 'AND equals' filter builder for demo
        clauses = []
        for kf, vf in filters.items():
            if isinstance(vf, list):
                # OR across list
                ors = [{"path":[kf], "operator":"Equal", "valueText": str(v)} for v in vf]
                clauses.append({"operator":"Or", "operands": ors})
            else:
                clauses.append({"path":[kf], "operator":"Equal", "valueText": str(vf)})
        if clauses:
            # AND all clauses
            if len(clauses) == 1:
                where = clauses[0]
            else:
                where = {"operator":"And", "operands": clauses}

    q = client.query.get(CLASS_NAME, ["text","source","url"]).with_near_text({"concepts":[query]}).with_limit(k)
    if where:
        q = q.with_where(where)
    res = q.do()
    data = res.get("data",{}).get("Get",{}).get(CLASS_NAME,[])
    out = []
    for i, item in enumerate(data):
        out.append({
            "id": f"weaviate-{i}",
            "score": 1.0/(i+1.5),
            "text": item.get("text",""),
            "source": item.get("source",""),
            "url": item.get("url","")
        })
    return out
