from typing import List, Dict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def rerank(query: str, docs: List[Dict]) -> List[Dict]:
    if not docs:
        return []
    texts = [d.get("text","") for d in docs]
    vec = TfidfVectorizer().fit_transform([query] + texts)
    sims = cosine_similarity(vec[0:1], vec[1:]).flatten()
    scored = []
    for d, s in zip(docs, sims):
        dd = dict(d)
        dd["score"] = float(s)
        scored.append(dd)
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored
