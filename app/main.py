from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from app.database.checkpointer import postgres_checkpointer
from app.dataset import APPLICATIONS
from app.graph.workflow import build_graph
from app.service import snapshots_to_history_items

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with postgres_checkpointer() as saver:
        app.state.checkpointer = saver
        app.state.graph = build_graph(saver)
        yield

app = FastAPI(title="Time-Travel Debugging Clinic", version="1.0.0", lifespan=lifespan,
              description="LangGraph screening demo with checkpoint history and replay.")

UI_PATH = Path(__file__).resolve().parent / "ui" / "index.html"

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard():
    return HTMLResponse(UI_PATH.read_text(encoding="utf-8"))

class ReplayRequest(BaseModel):
    checkpoint_id: str
    state_edit: dict[str, Any] | None = Field(default=None)

def get_graph():
    graph = getattr(app.state, "graph", None)
    if graph is None:
        raise HTTPException(status_code=503, detail="Graph is not ready")
    return graph

def get_applicant(application_id: str):
    for item in APPLICATIONS:
        if item["application_id"] == application_id:
            return dict(item)
    raise HTTPException(status_code=404, detail="Application not found")

@app.get("/health")
def health():
    return {"status":"ok","service":"time-travel-debugging-clinic"}

@app.get("/applications")
def applications():
    return {"count":len(APPLICATIONS),"applications":APPLICATIONS}

@app.post("/screen/batch")
def screen_batch():
    graph = get_graph()
    rows = []
    for applicant in APPLICATIONS:
        thread_id = applicant["application_id"]
        result = graph.invoke({"applicant":dict(applicant),"checks":[]},
                              config={"configurable":{"thread_id":thread_id}})
        rows.append({"thread_id":thread_id,"application_id":thread_id,
                     "decision":result.get("decision"),"risk_score":result.get("risk_score"),
                     "route":result.get("route"),"checks_count":len(result.get("checks",[]))})
    return {"count":len(rows),"results":rows}

@app.post("/screen/{application_id}")
def screen_one(application_id: str):
    graph = get_graph()
    applicant = get_applicant(application_id)
    config = {"configurable":{"thread_id":application_id}}
    result = graph.invoke({"applicant":applicant,"checks":[]}, config=config)
    return {"thread_id":application_id,"result":result.get("final_result",result)}

@app.get("/threads/{thread_id}/history")
def history(thread_id: str):
    graph = get_graph()
    try:
        snapshots = list(graph.get_state_history({"configurable":{"thread_id":thread_id}}))
        items = snapshots_to_history_items(snapshots)
        return {"thread_id":thread_id,"count":len(items),"checkpoints":items}
    except Exception as exc:
        raise HTTPException(status_code=500,detail=f"Unable to read history: {exc}")

@app.post("/threads/{thread_id}/replay")
def replay(thread_id: str, body: ReplayRequest):
    graph = get_graph()
    config = {"configurable":{"thread_id":thread_id}}
    try:
        snapshots = list(graph.get_state_history(config))
        selected = next((s for s in snapshots
                         if s.config.get("configurable",{}).get("checkpoint_id")==body.checkpoint_id),None)
        if selected is None:
            raise HTTPException(status_code=404,detail="Checkpoint not found for this thread")
        if body.state_edit:
            writes = (getattr(selected,"metadata",{}) or {}).get("writes") or {}
            as_node = next(iter(writes.keys()),None)
            graph.update_state(selected.config,body.state_edit,as_node=as_node)
            result = graph.invoke(None,config=config)
        else:
            result = graph.invoke(None,config=selected.config)
        return {"thread_id":thread_id,"replayed_from_checkpoint":body.checkpoint_id,
                "result":result.get("final_result",result)}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500,detail=f"Replay failed: {exc}")
