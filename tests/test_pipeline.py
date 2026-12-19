import unittest
import tempfile
import uuid
import time
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from fastapi.testclient import TestClient
from backend.config import settings
from backend.api.main import app,AnalyzeRequest
from backend.services.query_builder import SearchOptions,TweetQueryBuilder
from backend.services.demo import collect,analyze,classify
from backend.openai_analysis.analyzer import merge_results
from backend.services.exports import safe_cell,powerbi_rows
from backend.services.pipeline import run_pipeline

class TestQuery(unittest.TestCase):
    def test_empty(self):
        with self.assertRaises(ValueError): TweetQueryBuilder.build(SearchOptions(" "))
    def test_filters(self):
        q=TweetQueryBuilder.build(SearchOptions("Morocco",language="fr",time_range="last_7d",exclude_replies=True))
        self.assertIn("lang:fr",q);self.assertIn("since_time:",q);self.assertIn("-filter:replies",q)
    def test_demo_limit(self):
        self.assertEqual(len(collect("AI",5)),5)
    def test_demo_language(self):
        self.assertTrue(all(r["source_language"]=="ar" for r in collect("AI",100,"ar")))
    def test_baseline(self):
        self.assertEqual(classify("excellent")["sentiment"],"positive")
        self.assertEqual(classify("terrible")["sentiment"],"negative")
        self.assertEqual(classify("meeting at noon")["sentiment"],"neutral")
        self.assertIsNone(classify("good")["confidence"])

class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.rows=[{"tweet_id":"1","tweet_text":"post","source_language":"en"}]
        self.label={"tweet_id":"1","detected_language":"English","sentiment":"positive","opinion_category":"sports","explanation":"test","confidence":0.8}
    def test_valid(self):
        a=merge_results(self.rows,{"results":[self.label]})[0]
        self.assertEqual(a["detected_language"],"en");self.assertEqual(a["sentiment"],"positive")
    def test_missing_unknown(self):
        self.assertEqual(merge_results(self.rows,{"results":[]})[0]["sentiment"],"unknown")
    def test_invalid(self):
        self.assertEqual(merge_results(self.rows,{"results":[{**self.label,"confidence":3}]})[0]["analysis_status"],"invalid_response")
    def test_duplicates(self):
        self.assertEqual(merge_results(self.rows,{"results":[self.label,self.label]})[0]["sentiment"],"unknown")
    def test_csv_safe(self):
        self.assertEqual(safe_cell("=1+1"),"'=1+1")
        self.assertEqual(safe_cell(42),42)
    def test_export_schema(self):
        df=powerbi_rows([{"tweet_id":"0000123","tweet_text":"Bonjour","sentiment":"unknown","confidence":None}])
        self.assertEqual(df.tweet_id.iloc[0],"0000123")
        self.assertTrue(pd.isna(df.sentiment_score.iloc[0]))
        self.assertTrue(pd.isna(df.confidence.iloc[0]))
        self.assertNotIn("translated_text",df.columns)

class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.patch=patch.object(settings,"DATA_DIR",Path(self.temp.name));self.patch.start()
    def tearDown(self):
        self.patch.stop();self.temp.cleanup()
    def test_offline_end_to_end(self):
        ident=str(uuid.uuid4());stages=[]
        r=run_pipeline(AnalyzeRequest(topic="AI",limit=20),ident,lambda s,n,t:stages.append(s))
        self.assertEqual(r["summary"]["total"],20)
        self.assertEqual(r["mode"],"demo")
        self.assertNotIn("streaming",stages)
        self.assertTrue((settings.DATA_DIR/"exports"/f"{ident}_powerbi.csv").exists())
        self.assertEqual(len(pd.read_csv(settings.DATA_DIR/"exports"/f"{ident}.csv")),20)
    def test_api(self):
        with TestClient(app) as client:
            self.assertEqual(client.get("/api/health").status_code,200)
            self.assertEqual(client.post("/api/jobs",json={"topic":" "}).status_code,422)
            response=client.post("/api/jobs",json={"topic":"AI","limit":10})
            self.assertEqual(response.status_code,202)
            ident=response.json()["run_id"]
            for _ in range(200):
                job=client.get(f"/api/jobs/{ident}").json()
                if job["status"] in {"complete","failed"}: break
                time.sleep(.02)
            self.assertEqual(job["status"],"complete")
            self.assertEqual(job["result"]["summary"]["total"],10)
            self.assertEqual(client.get(f"/api/runs/{ident}/powerbi").status_code,200)
            self.assertEqual(client.get("/api/powerbi/latest").status_code,200)
            self.assertEqual(len(client.get("/api/history").json()["runs"]),1)
    def test_live_disabled(self):
        with patch.object(settings,"ALLOW_LIVE",False),TestClient(app) as c:
            self.assertEqual(c.post("/api/jobs",json={"mode":"live"}).status_code,400)

if __name__=="__main__": unittest.main()
