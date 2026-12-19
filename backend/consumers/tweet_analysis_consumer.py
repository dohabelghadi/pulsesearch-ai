"""Fresh offsets before publishing prevent each run replaying all old messages."""
import json
import time
from backend.config import settings

def ensure_topics():
    from kafka.admin import KafkaAdminClient, NewTopic
    from kafka.errors import TopicAlreadyExistsError
    admin = KafkaAdminClient(bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                             request_timeout_ms=20000)
    try:
        existing = set(admin.list_topics())
        missing = [NewTopic(name=x, num_partitions=1, replication_factor=1)
                   for x in [settings.RAW_TWEETS_TOPIC, settings.ANALYZED_TWEETS_TOPIC] if x not in existing]
        if missing:
            try:
                admin.create_topics(missing)
            except TopicAlreadyExistsError:
                pass
    finally:
        admin.close()

class TweetAnalysisConsumer:
    def __init__(self, run_id):
        from kafka import KafkaConsumer, TopicPartition
        self.run_id = run_id
        self.consumer = KafkaConsumer(bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            enable_auto_commit=False, group_id=None, auto_offset_reset="latest",
            value_deserializer=lambda value: json.loads(value.decode("utf-8")))
        try:
            partitions = self.consumer.partitions_for_topic(settings.RAW_TWEETS_TOPIC)
            if not partitions:
                raise RuntimeError("Raw Kafka topic has no partitions")
            assigned = [TopicPartition(settings.RAW_TWEETS_TOPIC, p) for p in sorted(partitions)]
            self.consumer.assign(assigned)
            offsets = self.consumer.end_offsets(assigned)
            for partition, offset in offsets.items():
                self.consumer.seek(partition, offset)
        except Exception:
            self.close()
            raise

    def collect(self, expected_ids, timeout_seconds=90):
        expected_ids = set(expected_ids)
        collected = {}
        deadline = time.monotonic() + timeout_seconds
        while len(collected) < len(expected_ids) and time.monotonic() < deadline:
            for messages in self.consumer.poll(timeout_ms=1000).values():
                for message in messages:
                    tweet = message.value
                    if tweet.get("run_id") == self.run_id and tweet.get("tweet_id") in expected_ids:
                        collected[tweet["tweet_id"]] = tweet
        if set(collected) != expected_ids:
            raise RuntimeError(f"Kafka received {len(collected)} of {len(expected_ids)} expected messages")
        return list(collected.values())

    def close(self):
        self.consumer.close()
