"""Offline demonstration on fictional posts. No external services are contacted."""
import json
import re
from datetime import datetime, timedelta, timezone
from backend.config import PROJECT_ROOT

LEXICON = {
    "positive": {"great","excellent","love","happy","helpful","success","good","amazing","improved","useful","excellent","super","heureux","utile","bravo","génial","ممتاز","رائع","جيد","نجاح","مفيد"},
    "negative": {"bad","hate","terrible","worried","awful","failed","poor","disappointed","risk","slow","déçu","mauvais","lent","inquiet","terrible","سيئ","فشل","خطر","مقلق","محبط"},
}

def classify(text, language="en"):
    tokens = set(re.findall(r"[^\W\d_]+", text.casefold(), flags=re.UNICODE))
    scores = {k: len(tokens & values) for k, values in LEXICON.items()}
    sentiment = "neutral" if scores["positive"] == scores["negative"] else max(scores, key=scores.get)
    return {"sentiment": sentiment, "detected_language": language,
            "opinion_category": "general_discussion",
            "explanation": "Offline keyword baseline; not an LLM judgment.",
            "confidence": None, "analysis_status": "ok"}

def collect(topic, limit, language=None, **_):
    fixture = json.loads((PROJECT_ROOT / "data/sample/fictional_posts.json").read_text(encoding="utf-8"))
    rows = [r for r in fixture if not language or r["language"] == language]
    now = datetime(2026, 1, 15, tzinfo=timezone.utc)
    return [{"tweet_id": f"demo-{i:03d}", "tweet_text": r["text"].replace("{topic}", topic),
             "username": "fictional_demo", "author_name": "Synthetic example", "tweet_url": "",
             "source_language": r["language"], "created_at": (now - timedelta(hours=i)).isoformat(),
             "likes": (i * 7) % 39, "retweets": i % 8, "replies": i % 5, "quotes": i % 3,
             "views": 10 + (i * 19) % 230, "original_topic": topic, "search_query": topic}
            for i, r in enumerate(rows[:limit], 1)]

def analyze(rows):
    return [{**r, **classify(r["tweet_text"], r["source_language"])} for r in rows]
