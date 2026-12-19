import json
from backend.config import settings

class TweetKafkaProducer:
    def __init__(self):
        from kafka import KafkaProducer
        self.producer = KafkaProducer(
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            acks="all", retries=3, request_timeout_ms=30000,
            value_serializer=lambda value: json.dumps(value, ensure_ascii=False).encode("utf-8"),
            key_serializer=lambda key: key.encode("utf-8") if key else None,
        )

    def send_raw_tweets(self, tweets, run_id):
        futures = [self.producer.send(settings.RAW_TWEETS_TOPIC,
                   key=f"{run_id}:{tweet['tweet_id']}", value={**tweet,"run_id":run_id})
                   for tweet in tweets]
        for future in futures:
            future.get(timeout=30)
        return len(futures)

    def send_analyzed_tweet(self, row):
        return self.producer.send(settings.ANALYZED_TWEETS_TOPIC,
                                  key=f"{row['run_id']}:{row['tweet_id']}", value=row).get(timeout=30)

    def close(self):
        self.producer.close(timeout=10)
