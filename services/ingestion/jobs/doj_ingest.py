import os, re, time, argparse
from typing import List, Dict, Any
import feedparser, requests
from bs4 import BeautifulSoup
from services.retrieval.elastic_client import es_client, ensure_index, index_docs
from services.retrieval.weaviate_client import vec_client, ensure_class, upsert_chunks
from services.graph.neo4j_tools import upsert_relation

DOJ_RSS = "https://www.justice.gov/justice-news/rss"

def fetch_rss(limit: int=20) -> List[Dict[str, Any]]:
    feed = feedparser.parse(DOJ_RSS)
    items = []
    for e in feed.entries[:limit]:
        items.append({
            "title": e.get("title",""),
            "url": e.get("link"),
            "published": e.get("published","")
        })
    return items

def fetch_page(url: str) -> str:
    try:
        r = requests.get(url, timeout=15)
        r.raise_for_status()
        html = r.text
        soup = BeautifulSoup(html, "html.parser")
        # get main content text
        for sel in [".content","article",".field-item"]:
            el = soup.select_one(sel)
            if el and el.get_text(strip=True):
                return el.get_text(separator=" ", strip=True)
        return soup.get_text(separator=" ", strip=True)
    except Exception as e:
        return ""

def clean_text(txt: str) -> str:
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt

def chunk_text(txt: str, max_tokens: int=800, overlap: int=80) -> List[str]:
    # naive by words
    words = txt.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = words[i:i+max_tokens]
        chunks.append(" ".join(chunk))
        i += max_tokens - overlap
    return chunks

def simple_ner_pairs(txt: str) -> List[tuple]:
    # naive heuristic: capitalized words sequences as entities, seek 'of'/'at' patterns
    ents = re.findall(r"(?:[A-Z][a-z]+(?:\s[A-Z][a-z]+){0,2})", txt)
    pairs = []
    for i in range(len(ents)-1):
        a, b = ents[i], ents[i+1]
        if a != b:
            pairs.append((a, b))
    # Also look for "Person of Org" pattern
    for m in re.finditer(r"([A-Z][a-z]+\s[A-Z][a-z]+)\s+(?:of|at)\s+([A-Z][\w&\s]{2,})", txt):
        pairs.append((m.group(1).strip(), m.group(2).strip()))
    # dedup
    seen = set(); out = []
    for p in pairs:
        if p not in seen:
            seen.add(p); out.append(p)
    return out[:10]

def to_es_doc(chunk: str, item: Dict[str,Any]) -> Dict[str,Any]:
    return {
        "text": chunk,
        "entities": [],
        "topics": ["doj_press"],
        "date": item.get("published",""),
        "jurisdiction": "",
        "source": "DOJ Press Release",
        "url": item.get("url","")
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()

    items = fetch_rss(args.limit)
    print(f"Fetched {len(items)} RSS items")

    # Fetch + clean + chunk
    docs_for_es = []
    chunks_for_vec = []
    for it in items:
        txt = clean_text(fetch_page(it["url"]))
        if not txt: 
            continue
        chs = chunk_text(txt, 400, 60)
        for ch in chs:
            docs_for_es.append(to_es_doc(ch, it))
            chunks_for_vec.append({
                "text": ch,
                "source": "DOJ Press Release",
                "url": it["url"]
            })
        # naive relation extraction -> Neo4j
        for (a,b) in simple_ner_pairs(txt):
            try:
                upsert_relation(a, b, rel="ASSOCIATED_WITH", source="DOJ Press Release", url=it["url"], date=it.get("published",""))
            except Exception as e:
                pass

    # Index to Elastic
    try:
        es = es_client()
        ensure_index(es)
        index_docs(es, docs_for_es)
        print(f"Indexed {len(docs_for_es)} chunks to Elastic")
    except Exception as e:
        print("Elastic indexing failed:", e)

    # Upsert to Weaviate
    try:
        vc = vec_client()
        ensure_class(vc)
        upsert_chunks(vc, chunks_for_vec)
        print(f"Upserted {len(chunks_for_vec)} chunks to Weaviate")
    except Exception as e:
        print("Weaviate upsert failed:", e)

if __name__ == "__main__":
    main()
