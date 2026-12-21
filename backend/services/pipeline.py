"""One bounded search job. Demo mode bypasses Kafka, Cassandra and remote APIs."""
from contextlib import ExitStack
import time
from backend.config import settings
from backend.services.query_builder import SearchOptions, TweetQueryBuilder
from backend.services.exports import save_json, export_run, summarize
from backend.services import demo

def collect_live(payload):
    from backend.tweet_providers.twitterapi_io_provider import TwitterAPIIOProvider
    provider = TwitterAPIIOProvider()
    options = SearchOptions(topic=payload.topic, limit=payload.limit, query_type=payload.query_type,
             language=payload.language, time_range=payload.time_range,
             include_related_terms=payload.include_related_terms,
             exclude_retweets=payload.exclude_retweets, exclude_replies=payload.exclude_replies)
    query = TweetQueryBuilder.build(options)
    rows = provider.search_tweets(query, limit=payload.limit, query_type=payload.query_type)
    return rows, query

def run_pipeline(payload, run_id, progress):
    started = time.monotonic()
    stage_times = {}
    def step(name, count=0, total=0):
        if current[0]:
            stage_times[current[0]] = round(time.monotonic() - current[1], 3)
        current[:] = [name,time.monotonic()]
        progress(name,count,total)
    current = [None,started]
    step("collecting")
    mode = payload.mode
    notices = []
    if mode == "demo":
        rows = demo.collect(payload.topic,payload.limit,payload.language)
        query = payload.topic
        notices.append("Fictional sample posts, keyword baseline; external APIs and Kafka/Cassandra are bypassed.")
        if payload.time_range != "none" or payload.query_type != "Latest":
            notices.append("Live search time range and ranking do not apply to the offline sample.")
    else:
        if not settings.ALLOW_LIVE or not settings.OPENAI_API_KEY or not (settings.SORSA_API_KEY or settings.TWITTERAPI_IO_KEY):
            raise ValueError("Live mode is disabled or credentials are missing.")
        rows, query = collect_live(payload)
    if not rows:
        raise ValueError("No posts found with these filters. Change the topic or filters and retry.")
    for row in rows:
        row.update(run_id=run_id, original_topic=payload.topic, mode=mode, search_query=query)
    count = len(rows)
    if count < payload.limit:
        notices.append(f"Collected {count} of {payload.limit} requested posts; no additional records were generated.")
    save_json(settings.DATA_DIR/"raw"/f"{run_id}.json",rows)
    if mode == "demo":
        step("analyzing",0,count)
        analyzed = demo.analyze(rows)
        progress("analyzing",len(analyzed),count)
    else:
        from backend.consumers.tweet_analysis_consumer import TweetAnalysisConsumer, ensure_topics
        from backend.producers.tweet_producer import TweetKafkaProducer
        from backend.openai_analysis.analyzer import OpenAITweetAnalyzer
        from backend.database.cassandra_client import CassandraTweetRepository
        with ExitStack() as stack:
            step("streaming",0,count)
            ensure_topics()
            consumer = TweetAnalysisConsumer(run_id)
            stack.callback(consumer.close)
            producer = TweetKafkaProducer()
            stack.callback(producer.close)
            producer.send_raw_tweets(rows,run_id)
            received = consumer.collect([r["tweet_id"] for r in rows])
            progress("streaming",len(received),count)
            step("analyzing",0,count)
            analyzer = OpenAITweetAnalyzer()
            stack.callback(analyzer.close)
            analyzed = []
            for i in range(0,count,settings.OPENAI_BATCH_SIZE):
                analyzed.extend(analyzer.analyze_batch(received[i:i+settings.OPENAI_BATCH_SIZE],payload.topic))
                progress("analyzing",len(analyzed),count)
            step("storing",0,count)
            repository = CassandraTweetRepository()
            stack.callback(repository.close)
            for n,row in enumerate(analyzed,1):
                producer.send_analyzed_tweet(row)
                repository.insert_analyzed_tweet(row)
                progress("storing",n,count)
        invalid = sum(r["analysis_status"] != "ok" for r in analyzed)
        if invalid:
            notices.append(f"{invalid} records have missing or invalid model responses and are marked unknown.")
    step("exporting",0,count)
    result = {"run_id":run_id,"mode":mode,"original_topic":payload.topic,"built_query":query,
            "query_type":payload.query_type,"limit_requested":payload.limit,"limit_collected":count,
            "language_filter":payload.language or "any","time_range":payload.time_range,"notices":notices,
            "summary":summarize(analyzed),"tweets":analyzed,
            "metrics":{"duration_seconds":round(time.monotonic()-started,3),"stage_seconds":stage_times,
                       "analyzed_records":len(analyzed),"valid_labels":sum(r["analysis_status"]=="ok" for r in analyzed)},
            "files":{"json":f"/api/runs/{run_id}/json","csv":f"/api/runs/{run_id}/csv",
                     "powerbi":f"/api/runs/{run_id}/powerbi"}}
    export_run(run_id,result)
    step("complete",count,count)
    result["metrics"]["duration_seconds"] = round(time.monotonic()-started,3)
    result["metrics"]["stage_seconds"] = dict(stage_times)
    save_json(settings.DATA_DIR/"processed"/f"{run_id}.json",result)
    return result
