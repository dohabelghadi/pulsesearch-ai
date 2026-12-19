from datetime import datetime, timezone
from typing import Dict, Any

import re

from backend.config import settings


class CassandraTweetRepository:
    def __init__(self) -> None:
        from cassandra.cluster import Cluster
        from cassandra.policies import DCAwareRoundRobinPolicy
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", settings.CASSANDRA_KEYSPACE):
            raise ValueError("Invalid keyspace")
        self.cluster = Cluster(
            contact_points=[settings.CASSANDRA_HOST],
            port=settings.CASSANDRA_PORT,
            protocol_version=4,
            load_balancing_policy=DCAwareRoundRobinPolicy(local_dc="datacenter1")
        )

        self.session = self.cluster.connect()

        self.session.execute(f"""
            CREATE KEYSPACE IF NOT EXISTS {settings.CASSANDRA_KEYSPACE}
            WITH replication = {{
                'class': 'SimpleStrategy',
                'replication_factor': 1
            }}
        """)

        self.session.set_keyspace(settings.CASSANDRA_KEYSPACE)

        self.session.execute("""
            CREATE TABLE IF NOT EXISTS analyzed_tweets (
                run_id text,
                tweet_id text,
                search_query text,
                username text,
                author_name text,
                tweet_text text,
                tweet_url text,
                created_at text,
                source_language text,
                detected_language text,
                sentiment text,
                opinion_category text,
                explanation text,
                confidence double,
                likes int,
                retweets int,
                replies int,
                quotes int,
                views int,
                processed_at timestamp,
                PRIMARY KEY ((run_id), tweet_id)
            )
        """)

        self.insert_stmt = self.session.prepare("""
            INSERT INTO analyzed_tweets (
                run_id,
                tweet_id,
                search_query,
                username,
                author_name,
                tweet_text,
                tweet_url,
                created_at,
                source_language,
                detected_language,
                sentiment,
                opinion_category,
                explanation,
                confidence,
                likes,
                retweets,
                replies,
                quotes,
                views,
                processed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """)

    def insert_analyzed_tweet(self, tweet: Dict[str, Any]) -> None:
        self.session.execute(
            self.insert_stmt,
            (
                tweet.get("run_id", ""),
                tweet.get("tweet_id", ""),
                tweet.get("search_query", ""),
                tweet.get("username", ""),
                tweet.get("author_name", ""),
                tweet.get("tweet_text", ""),
                tweet.get("tweet_url", ""),
                tweet.get("created_at", ""),
                tweet.get("source_language", ""),
                tweet.get("detected_language", ""),
                tweet.get("sentiment", ""),
                tweet.get("opinion_category", ""),
                tweet.get("explanation", ""),
                tweet.get("confidence"),
                int(tweet.get("likes", 0) or 0),
                int(tweet.get("retweets", 0) or 0),
                int(tweet.get("replies", 0) or 0),
                int(tweet.get("quotes", 0) or 0),
                int(tweet.get("views", 0) or 0),
                datetime.now(timezone.utc)
            )
        )
    def close(self):
        self.cluster.shutdown()
