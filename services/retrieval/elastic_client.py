import os
from typing import List, Dict, Any, Optional
from elasticsearch import Elasticsearch

ES_URL = os.getenv("ES_URL", "http://localhost:9200")
ES_INDEX = os.getenv("ES_INDEX", "sentinel_docs")

def es_client() -> Elasticsearch:
    return Elasticsearch(ES_URL, verify_certs=False)

def ensure_index(es: Elasticsearch):
    if not es.indices.exists(index=ES_INDEX):
        es.indices.create(index=ES_INDEX, mappings={
            "properties": {
                "text": {"type": "text"},
                "entities": {"type": "keyword"},
                "topics": {"type": "keyword"},
                "date": {"type": "date"},
                "jurisdiction": {"type": "keyword"},
                "source": {"type": "keyword"},
                "url": {"type": "keyword"}
            }
        })

def index_docs(es: Elasticsearch, docs: List[Dict[str, Any]]):
    from elasticsearch.helpers import bulk
    actions = []
    for d in docs:
        actions.append({"_op_type":"index", "_index": ES_INDEX, "_source": d})
    if actions:
        bulk(es, actions, refresh=True)

def bm25_search(es: Elasticsearch, query: str, filters: Optional[Dict[str, Any]]=None, k: int=20) -> List[Dict[str, Any]]:
    filt = []
    if filters:
        for key, val in filters.items():
            if isinstance(val, list):
                filt.append({"terms": {key: val}})
            else:
                filt.append({"term": {key: val}})
    body = {
        "size": k,
        "query": {
            "bool": {
                "must": [{"multi_match": {"query": query, "fields": ["text^3","entities","topics"]}}],
                "filter": filt
            }
        }
    }
    res = es.search(index=ES_INDEX, body=body)
    out = []
    for hit in res["hits"]["hits"]:
        src = hit["_source"]
        out.append({
            "id": hit["_id"],
            "score": hit["_score"],
            "text": src.get("text",""),
            "source": src.get("source",""),
            "url": src.get("url","")
        })
    return out
