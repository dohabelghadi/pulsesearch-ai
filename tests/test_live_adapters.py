"""Offline mocks test live orchestration without disclosing credentials or spending API credits."""
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock
from types import SimpleNamespace
from backend.config import settings
from backend.api.main import AnalyzeRequest
from backend.services.pipeline import run_pipeline
from backend.consumers.tweet_analysis_consumer import TweetAnalysisConsumer
from backend.tweet_providers.twitterapi_io_provider import TwitterAPIIOProvider
from backend.openai_analysis.analyzer import merge_results

class TestLiveAdapters(unittest.TestCase):
    def test_sorsa_search(self):
        with patch.object(settings, "SORSA_API_KEY", "mock"), patch("httpx.post") as post:
            post.return_value.json.return_value = {
                "tweets": [{"id": "42", "full_text": "Test", "user": {"username": "demo"},
                            "likes_count": 3, "view_count": 12}],
                "next_cursor": "same",
            }
            rows = TwitterAPIIOProvider().search_tweets("test", query_type="Top", sleep_seconds=0)
            self.assertEqual(post.call_count, 2)
            self.assertEqual(post.call_args.kwargs["headers"], {"ApiKey": "mock"})
            self.assertEqual(post.call_args.kwargs["json"],
                             {"query": "test", "order": "popular", "next_cursor": "same"})
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["tweet_url"], "https://x.com/demo/status/42")
            self.assertEqual((rows[0]["likes"], rows[0]["views"]), (3, 12))

    def test_repeated_cursor_stops_collection(self):
        provider=object.__new__(TwitterAPIIOProvider)
        response=MagicMock()
        response.json.return_value={"tweets":[{"id":"post1","text":"Test"}],"next_cursor":"same","has_next_page":True}
        with patch.object(provider,"_safe_request",return_value=response) as request:
            rows=provider.search_tweets("test",limit=5,sleep_seconds=0)
        self.assertEqual(len(rows),1);self.assertEqual(request.call_count,2)

    def test_consumer_filters_run(self):
        consumer=object.__new__(TweetAnalysisConsumer);consumer.run_id="run-1"
        consumer.consumer=MagicMock()
        consumer.consumer.poll.return_value={"partition":[SimpleNamespace(value={"run_id":"old","tweet_id":"A"}),SimpleNamespace(value={"run_id":"run-1","tweet_id":"B"}),SimpleNamespace(value={"run_id":"run-1","tweet_id":"A"}),SimpleNamespace(value={"run_id":"run-1","tweet_id":"A"})]}
        rows=consumer.collect(["A","B"],timeout_seconds=1)
        self.assertEqual({r["tweet_id"] for r in rows},{"A","B"});self.assertEqual(len(rows),2)

    def test_invalid_results_shape(self):
        r=merge_results([{"tweet_id":"A"}],{"results":None})[0]
        self.assertEqual(r["sentiment"],"unknown")

    def test_live_orchestration_mocked(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(settings,"DATA_DIR",Path(tmp)),patch.object(settings,"ALLOW_LIVE",True),patch.object(settings,"OPENAI_API_KEY","mock"),patch.object(settings,"TWITTERAPI_IO_KEY","mock"),patch("backend.services.pipeline.collect_live") as collect,patch("backend.consumers.tweet_analysis_consumer.ensure_topics"),patch("backend.consumers.tweet_analysis_consumer.TweetAnalysisConsumer") as consumer,patch("backend.producers.tweet_producer.TweetKafkaProducer") as producer,patch("backend.openai_analysis.analyzer.OpenAITweetAnalyzer") as analyzer,patch("backend.database.cassandra_client.CassandraTweetRepository") as repo:
            row={"tweet_id":"A","tweet_text":"test","source_language":"en"}
            collect.return_value=([row],"test")
            consumer.return_value.collect.side_effect=lambda ids:[row]
            analyzer.return_value.analyze_batch.side_effect=lambda rows,topic:[{**r,"sentiment":"positive","detected_language":"en","opinion_category":"general_discussion","explanation":"mock response","confidence":.8,"analysis_status":"ok"} for r in rows]
            stages=[]
            r=run_pipeline(AnalyzeRequest(mode="live",topic="test",limit=1),"mock-run",lambda s,n,t:stages.append(s))
            self.assertEqual(r["mode"],"live")
            self.assertEqual(r["summary"]["sentiment"],{"positive":1})
            self.assertIn("streaming",stages);self.assertIn("storing",stages)
            producer.return_value.send_raw_tweets.assert_called_once()
            producer.return_value.send_analyzed_tweet.assert_called_once()
            repo.return_value.insert_analyzed_tweet.assert_called_once()
            self.assertTrue(all(m.return_value.close.called for m in [consumer,producer,analyzer,repo]))
