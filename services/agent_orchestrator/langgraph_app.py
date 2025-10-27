from typing import Dict, Any, List
from langgraph.graph import StateGraph, END
from pydantic import BaseModel
from services.retrieval.hybrid import HybridRetriever
from services.graph.neo4j_tools import graph_query
from libs.observability.langfuse_adapter import lf_trace

class S(BaseModel):
    query: str
    filters: dict | None = None
    intent: str | None = None
    docs: list | None = None
    kg: list | None = None
    answer: str | None = None
    citations: list | None = None

retriever = HybridRetriever()

def classify(s: S) -> S:
    q = s.query.lower()
    intent = "graph" if any(w in q for w in ["graph","network","connections","connected"]) else "hybrid"
    lf_trace("classify", inputs={"q": s.query}, outputs={"intent": intent})
    return s.model_copy(update={"intent": intent})

def retrieve_docs(s: S) -> S:
    docs = retriever.search(s.query, k=8, filters=s.filters or {})
    lf_trace("retrieve_docs", inputs={"q": s.query}, outputs={"n_docs": len(docs)})
    return s.model_copy(update={"docs": docs})

def query_graph_node(s: S) -> S:
    kg = graph_query(s.query)
    lf_trace("query_graph", inputs={"q": s.query}, outputs={"n_edges": len(kg)})
    return s.model_copy(update={"kg": kg})

def synthesize(s: S) -> S:
    citations: List[dict] = []
    if s.intent == "graph":
        kg = s.kg or []
        answer = f"Found {len(kg)} graph relationships for your query."
        citations = [{"source": r.get("source"), "url": r.get("url"), "snippet": f"{r['nodes'][0]}-{r['relation']}->{r['nodes'][1]}"} for r in kg]
    else:
        docs = s.docs or []
        text = " ".join(d.get("text","") for d in docs[:3])
        answer = f"Top evidence suggests: {text[:220]}..." if text else "No evidence found."
        citations = [{"source": d.get("source"), "url": d.get("url"), "snippet": d.get("text")} for d in docs]
    lf_trace("synthesize", inputs={"mode": s.intent}, outputs={"answer_len": len(answer), "n_citations": len(citations)})
    return s.model_copy(update={"answer": answer, "citations": citations})

def safety(s: S) -> S:
    # stub: in production implement policy checks and redaction
    lf_trace("safety", inputs={}, outputs={"pass": True})
    return s

# Build the graph
g = StateGraph(S)
g.add_node("classify", classify)
g.add_node("retrieve_docs", retrieve_docs)
g.add_node("query_graph", query_graph_node)
g.add_node("synthesize", synthesize)
g.add_node("safety", safety)

g.add_edge("classify", "retrieve_docs")
g.add_edge("classify", "query_graph")
g.add_edge(["retrieve_docs", "query_graph"], "synthesize")
g.add_edge("synthesize", "safety")
g.set_entry_point("classify")
g.add_edge("safety", END)

app = g.compile()
