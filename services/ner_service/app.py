from fastapi import FastAPI
from pydantic import BaseModel
import re

app = FastAPI(title="NER/RE Service", version="0.1.0")

class TextRequest(BaseModel):
    text: str

class Pair(BaseModel):
    subj: str
    obj: str
    rel: str = "ASSOCIATED_WITH"

def simple_ner_pairs(txt: str):
    ents = re.findall(r"(?:[A-Z][a-z]+(?:\s[A-Z][a-z]+){0,2})", txt)
    pairs = []
    for i in range(len(ents)-1):
        a, b = ents[i], ents[i+1]
        if a != b:
            pairs.append((a, b))
    for m in re.finditer(r"([A-Z][a-z]+\s[A-Z][a-z]+)\s+(?:of|at)\s+([A-Z][\w&\s]{2,})", txt):
        pairs.append((m.group(1).strip(), m.group(2).strip()))
    # dedup
    seen = set(); out = []
    for p in pairs:
        if p not in seen:
            seen.add(p); out.append(p)
    return out

@app.post("/extract")
def extract(req: TextRequest):
    pairs = simple_ner_pairs(req.text)
    return {"pairs": [{"subj": a, "obj": b, "rel": "ASSOCIATED_WITH"} for a,b in pairs]}
