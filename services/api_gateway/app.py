import time, uuid, os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from libs.observability.trace import trace
from libs.schemas.api import AskRequest, AnswerResponse, Citation
from services.agent_orchestrator.langgraph_app import app as lg_app, S

app = FastAPI(title="SentinelGraph API", version="0.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ALLOW_ORIGINS","*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/healthz")
async def healthz():
    return {"ok": True, "version": "0.3.0"}

@app.post("/ask", response_model=AnswerResponse)
@trace(route="/ask")
async def ask(q: AskRequest):
    t0 = time.time()
    state = S(query=q.query, filters=q.filters)
    result = lg_app.invoke(state)
    latency = int((time.time() - t0)*1000)
    return AnswerResponse(
        answer=result.answer or "",
        citations=[Citation(**c) for c in (result.citations or [])],
        cost=0.0,
        latency_ms=latency,
        trace_id=str(uuid.uuid4())
    )
