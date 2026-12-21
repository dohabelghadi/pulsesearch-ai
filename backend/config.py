import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

class Settings:
    SORSA_API_KEY = os.getenv("SORSA_API_KEY", "").strip()
    TWITTERAPI_IO_KEY = os.getenv("TWITTERAPI_IO_KEY", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    RAW_TWEETS_TOPIC = os.getenv("RAW_TWEETS_TOPIC", "raw_tweets")
    ANALYZED_TWEETS_TOPIC = os.getenv("ANALYZED_TWEETS_TOPIC", "analyzed_tweets")
    CASSANDRA_HOST = os.getenv("CASSANDRA_HOST", "127.0.0.1")
    CASSANDRA_PORT = int(os.getenv("CASSANDRA_PORT", "9042"))
    CASSANDRA_KEYSPACE = os.getenv("CASSANDRA_KEYSPACE", "ai_tweets")
    DEFAULT_TWEET_LIMIT = 50
    MAX_TWEET_LIMIT = 100
    OPENAI_BATCH_SIZE = max(1, min(25, int(os.getenv("OPENAI_BATCH_SIZE", "10"))))
    ALLOW_LIVE = os.getenv("ALLOW_LIVE", "false").lower() == "true"
    DATA_DIR = Path(os.getenv("DATA_DIR", str(PROJECT_ROOT / "data")))
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")

settings = Settings()
