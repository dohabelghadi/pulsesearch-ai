"""Run-isolated JSON plus spreadsheet-safe CSV; no fabricated translations."""
import json
import os
import tempfile
from pathlib import Path
from collections import Counter
import pandas as pd
from backend.config import settings

def atomic_write(path, writer):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        tmp = Path(temp.name)
    try:
        writer(tmp)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)

def save_json(path, data):
    atomic_write(path, lambda p: p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"))

def safe_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value

def write_csv(path, df):
    df = df.copy()
    for col in df.columns:
        df[col] = df[col].map(safe_cell)
    atomic_write(path, lambda p: df.to_csv(p, index=False, encoding="utf-8-sig"))

def powerbi_rows(rows):
    df = pd.DataFrame(rows)
    def col(key, default=""):
        return df[key] if key in df.columns else pd.Series(default, index=df.index)
    out = pd.DataFrame(index=df.index)
    for key in ["tweet_id","username","author_name","tweet_url","created_at"]:
        out[key] = col(key).fillna("").astype(str)
    out["original_text"] = col("tweet_text").fillna("")
    out["sentiment"] = col("sentiment","unknown").fillna("unknown")
    out["opinion_category"] = col("opinion_category","unknown").fillna("unknown")
    out["language"] = col("detected_language").fillna("").replace("", pd.NA).fillna(col("source_language")).fillna("unknown")
    out["relevance"] = out["opinion_category"].map(lambda x: "not_relevant" if x=="not_relevant" else "unknown" if x=="unknown" else "relevant")
    out["explanation"] = col("explanation").fillna("")
    out["confidence"] = pd.to_numeric(col("confidence", None), errors="coerce")
    for key in ["likes","retweets","replies","quotes","views"]:
        out[key] = pd.to_numeric(col(key,0),errors="coerce").fillna(0).astype(int)
    out["tweet_count"] = 1
    for label in ["positive","neutral","negative"]:
        out[f"is_{label}"] = (out.sentiment==label).astype(int)
    out["sentiment_score"] = out.sentiment.map({"positive":1,"neutral":0,"negative":-1})
    out["search_topic"] = col("original_topic").fillna("")
    out["search_query"] = col("search_query").fillna("")
    out["analysis_status"] = col("analysis_status","unknown").fillna("unknown")
    out["mode"] = col("mode").fillna("")
    return out

def summarize(rows):
    return {"total":len(rows),
            "sentiment":dict(Counter(row.get("sentiment","unknown") for row in rows)),
            "categories":dict(Counter(row.get("opinion_category","unknown") for row in rows)),
            "languages":dict(Counter(row.get("detected_language") or row.get("source_language") or "unknown" for row in rows)),
            "analysis_status":dict(Counter(row.get("analysis_status","unknown") for row in rows))}

def export_run(run_id, result):
    root = settings.DATA_DIR
    rows = result["tweets"]
    save_json(root/"processed"/f"{run_id}.json", result)
    write_csv(root/"exports"/f"{run_id}.csv", pd.DataFrame(rows))
    write_csv(root/"exports"/f"{run_id}_powerbi.csv", powerbi_rows(rows))
    write_csv(root/"exports"/"latest_powerbi_final_clean.csv", powerbi_rows(rows))
