CREATE KEYSPACE IF NOT EXISTS ai_tweets
WITH replication = {
  'class': 'SimpleStrategy',
  'replication_factor': 1
};



CREATE TABLE IF NOT EXISTS ai_tweets.analyzed_tweets (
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
);