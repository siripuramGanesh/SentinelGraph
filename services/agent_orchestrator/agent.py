from typing import Dict, Any
from services.retrieval.hybrid import HybridRetriever
from services.graph.neo4j_tools import graph_query

class AgentOrchestrator:
    def __init__(self, retriever: HybridRetriever):
        self.retriever = retriever

    async def invoke(self, state: Dict[str, Any]) -> Dict[str, Any]:
        query = state.get("query","")
        mode = state.get("mode","auto")
        filters = state.get("filters", {})

        # basic intent: presence of words 'network', 'connections' => graph
        wants_graph = any(w in query.lower() for w in ["graph","network","connections","connected"])

        if mode == "graph" or wants_graph:
            kg = graph_query(query)
            # synthesize a minimal answer with provenance
            answer = f"Found {len(kg)} graph relationships related to your query."
            citations = [{"source": r.get("source"), "url": r.get("url"), "snippet": f"{r['nodes'][0]}-{r['relation']}->{r['nodes'][1]}"} for r in kg]
            return {"answer": answer, "citations": citations, "cost": 0.001, "latency_ms": 50}

        # hybrid path
        docs = self.retriever.search(query, k=6, filters=filters)
        text = " ".join(d.get("text","") for d in docs[:3])
        answer = f"Top evidence suggests: {text[:220]}..." if text else "No evidence found."
        citations = [{"source": d.get("source"), "url": d.get("url"), "snippet": d.get("text")} for d in docs]
        return {"answer": answer, "citations": citations, "cost": 0.002, "latency_ms": 60}
