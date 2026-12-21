"""Local single-user FastAPI service: offline demo by default, opt-in live jobs."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock
import json
import logging
import uuid
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator
from backend.config import settings
from backend.services.pipeline import run_pipeline

app = FastAPI(title="PulseSearch AI", version="2.0.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.CORS_ORIGINS,
                   allow_methods=["GET","POST"], allow_headers=["Content-Type"])
log = logging.getLogger("pulsesearch")
executor = ThreadPoolExecutor(max_workers=1)
jobs = {}
lock = Lock()

class AnalyzeRequest(BaseModel):
    topic: str = Field(default="AI",min_length=1,max_length=100)
    limit: int = Field(default=50,ge=1,le=100)
    mode: Literal["demo","live"] = "demo"
    query_type: Literal["Latest","Top"] = "Latest"
    time_range: Literal["none","last_24h","last_7d","last_30d","last_90d"] = "none"
    language: Literal["en","fr","ar"] | None = None
    include_related_terms: bool = True
    exclude_retweets: bool = True
    exclude_replies: bool = False

    @field_validator("topic")
    @classmethod
    def check_topic(cls, value):
        value=value.strip()
        if not value.strip("# ").strip():
            raise ValueError("Topic cannot be blank")
        return value

def _job(id, payload):
    def progress(stage,count,total):
        with lock:
            jobs[id].update(stage=stage,processed=count,total=total,status="running")
    try:
        result = run_pipeline(payload,id,progress)
        with lock:
            jobs[id].update(status="complete",stage="complete",result=result)
    except ValueError as exc:
        # Expected user-facing errors are controlled by the pipeline.
        with lock:
            jobs[id].update(status="failed",error="Search could not be completed; check filters and live configuration.")
        log.warning("Job %s rejected (%s)",id,type(exc).__name__)
    except Exception as exc:
        # Do not leak credentials or upstream payloads into responses.
        log.error("Job %s failed (%s)",id,type(exc).__name__)
        with lock:
            jobs[id].update(status="failed",error="Pipeline failed. Check service availability and local logs.")

@app.get("/api/health")
def health():
    return {"status":"ok","live_enabled":bool(settings.ALLOW_LIVE and (settings.SORSA_API_KEY or settings.TWITTERAPI_IO_KEY) and settings.OPENAI_API_KEY),
            "version":"2.0.0"}

@app.post("/api/jobs",status_code=202)
def start_job(payload: AnalyzeRequest):
    if payload.mode=="live" and not health()["live_enabled"]:
        raise HTTPException(400,"Live mode is disabled; configure credentials and ALLOW_LIVE=true.")
    id = str(uuid.uuid4())
    with lock:
        # One live/demo job at a time protects the shared stable export and API budget.
        if any(j["status"] in {"queued","running"} for j in jobs.values()):
            raise HTTPException(409,"A job is already running.")
        while len(jobs)>=10:
            jobs.pop(next(iter(jobs)))
        jobs[id] = {"run_id":id,"status":"queued","stage":"queued","processed":0,"total":0}
    executor.submit(_job,id,payload)
    return {"run_id":id,"status":"queued"}

@app.get("/api/jobs/{run_id}")
def job_status(run_id: uuid.UUID):
    with lock:
        job = jobs.get(str(run_id))
        if job is None:
            raise HTTPException(404,"Job not found.")
        return dict(job)

@app.get("/api/history")
def history():
    paths = sorted((settings.DATA_DIR/"processed").glob("*.json"),key=lambda p:p.stat().st_mtime,reverse=True)
    runs=[]
    for p in paths[:30]:
        try:
            data=json.loads(p.read_text(encoding="utf-8"))
            runs.append({k:data[k] for k in ("run_id","original_topic","mode","summary")})
        except (ValueError,KeyError,OSError):
            continue
    return {"runs":runs}

@app.get("/api/runs/{run_id}")
def load_run(run_id: uuid.UUID):
    path=settings.DATA_DIR/"processed"/f"{run_id}.json"
    if not path.exists():
        raise HTTPException(404,"Run not found.")
    return json.loads(path.read_text(encoding="utf-8"))

@app.get("/api/runs/{run_id}/{kind}")
def download(run_id: uuid.UUID,kind: Literal["json","csv","powerbi"]):
    if kind=="json":
        path=settings.DATA_DIR/"processed"/f"{run_id}.json"
    else:
        suffix="_powerbi.csv" if kind=="powerbi" else ".csv"
        path=settings.DATA_DIR/"exports"/f"{run_id}{suffix}"
    if not path.is_file():
        raise HTTPException(404,"Export not found.")
    return FileResponse(path,filename=path.name)

@app.get("/api/powerbi/status")
def powerbi_status():
    return {"latest_powerbi_csv_exists":(settings.DATA_DIR/"exports"/"latest_powerbi_final_clean.csv").exists()}

@app.get("/api/powerbi/latest")
def latest_powerbi():
    file=settings.DATA_DIR/"exports"/"latest_powerbi_final_clean.csv"
    if not file.is_file():
        raise HTTPException(404,"Run an analysis first.")
    return FileResponse(file,filename=file.name,media_type="text/csv")
