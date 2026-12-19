
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import List, Optional


@dataclass
class SearchOptions:
    topic: str
    limit: int = 50
    query_type: str = "Latest"
    include_case_variants: bool = True
    include_hashtag_variants: bool = True
    include_related_terms: bool = True
    exclude_retweets: bool = True
    exclude_replies: bool = False
    language: Optional[str] = None
    time_range: Optional[str] = None


class TweetQueryBuilder:
    DEFAULT_RELATED_TERMS = {
        "motherhood": ["mother", "mothers", "mom", "moms", "momlife", "parenting", "parenthood", "maternal health", "working mothers", "single mother", "childcare", "pregnancy", "postpartum"],
        "ai": ["artificial intelligence", "machine learning", "deep learning", "generative AI", "ChatGPT", "OpenAI", "LLM", "automation", "AI tools"],
        "world cup": ["football", "soccer", "FIFA", "WorldCup", "World Cup 2026"],
        "world cup 2026": ["football", "soccer", "FIFA", "WorldCup", "World Cup"],
        "morocco": ["Maroc", "المغرب", "Morocco football", "Moroccan", "Rabat", "Casablanca", "Atlas Lions"],
        "maroc": ["Morocco", "المغرب", "football maroc", "Casablanca", "Rabat"],
        "climate": ["climate change", "global warming", "environment", "sustainability", "carbon emissions", "renewable energy"],
    }

    @staticmethod
    def build(options: SearchOptions) -> str:
        terms = TweetQueryBuilder._build_terms(options)
        parts = ["(" + " OR ".join(terms) + ")" if len(terms) > 1 else terms[0]]

        if options.exclude_retweets:
            parts.append("-filter:retweets")
        if options.exclude_replies:
            parts.append("-filter:replies")
        if options.language:
            parts.append(f"lang:{options.language}")

        time_filter = TweetQueryBuilder._build_time_filter(options.time_range)
        if time_filter:
            parts.append(time_filter)

        return " ".join(parts)

    @staticmethod
    def _build_terms(options: SearchOptions) -> List[str]:
        topic = options.topic.strip()
        if not topic.strip("# ").strip():
            raise ValueError("A non-empty topic is required.")
        topic_clean = topic.replace("#", "").strip()
        candidates = [topic]

        if options.include_case_variants:
            candidates.extend([topic_clean.lower(), topic_clean.upper(), topic_clean.title()])

        if " " in topic_clean:
            candidates.append(f'"{topic_clean}"')

        if options.include_hashtag_variants:
            hashtag_base = topic_clean.replace(" ", "")
            candidates.extend([f"#{hashtag_base}", f"#{hashtag_base.lower()}", f"#{hashtag_base.title()}"])

        if options.include_related_terms:
            for term in TweetQueryBuilder.DEFAULT_RELATED_TERMS.get(topic_clean.lower(), []):
                candidates.append(f'"{term}"' if " " in term else term)
                if options.include_hashtag_variants:
                    candidates.append("#" + term.replace(" ", ""))

        return TweetQueryBuilder._deduplicate(candidates)

    @staticmethod
    def _build_time_filter(time_range: Optional[str]) -> Optional[str]:
        if not time_range or time_range == "none":
            return None

        now = datetime.now(timezone.utc)
        days = {
            "last_24h": 1,
            "last_7d": 7,
            "last_30d": 30,
            "last_90d": 90,
        }.get(time_range)

        if not days:
            return None

        since = now - timedelta(days=days)
        return f"since_time:{int(since.timestamp())} until_time:{int(now.timestamp())}"

    @staticmethod
    def _deduplicate(items: List[str]) -> List[str]:
        seen = set()
        result = []
        for item in items:
            item = item.strip()
            key = item.lower()
            if item and key not in seen:
                seen.add(key)
                result.append(item)
        return result
