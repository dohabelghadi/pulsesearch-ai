import time
import httpx
from typing import Dict, List, Any, Optional

from backend.config import settings


class TwitterAPIIOProvider:
    use_sorsa = False
    BASE_URL = "https://api.twitterapi.io/twitter/tweet/advanced_search"

    def __init__(self) -> None:
        if settings.SORSA_API_KEY:
            self.use_sorsa = True
            self.headers = {"ApiKey": settings.SORSA_API_KEY}
            return
        if not settings.TWITTERAPI_IO_KEY:
            raise ValueError("Set SORSA_API_KEY or TWITTERAPI_IO_KEY in .env")

        self.headers = {
            "x-api-key": settings.TWITTERAPI_IO_KEY
        }

    def search_tweets(
        self,
        query: str,
        limit: int = 50,
        query_type: str = "Latest",
        sleep_seconds: float = 6.0
    ) -> List[Dict[str, Any]]:
        collected: List[Dict[str, Any]] = []
        seen_ids = set()
        next_cursor: Optional[str] = None
        seen_cursors = set()
        pages = 0

        while len(collected) < limit and pages < 20:
            pages += 1
            params = {
                "query": query,
                "queryType": query_type
            }

            if next_cursor:
                params["cursor"] = next_cursor

            response = self._safe_request(params=params)

            data = response.json()

            if self.use_sorsa and not isinstance(data.get("tweets"), list):
                raise ValueError("Sorsa response missing tweets")
            tweets = data.get("tweets") or data.get("data") or []
            if not tweets:
                break

            for tweet in tweets:
                normalized = self._normalize_tweet(tweet, query)
                tweet_id = normalized.get("tweet_id")

                if tweet_id and tweet_id not in seen_ids:
                    collected.append(normalized)
                    seen_ids.add(tweet_id)

                if len(collected) >= limit:
                    break

            print(f"Collected so far: {len(collected)}/{limit}")

            next_cursor = (
                data.get("next_cursor")
                or data.get("nextCursor")
                or data.get("cursor")
            )

            has_next_page = data.get("has_next_page", data.get("hasNextPage", bool(next_cursor)))

            if not has_next_page or not next_cursor or next_cursor in seen_cursors:
                break

            seen_cursors.add(next_cursor)
            if len(collected) >= limit:
                break
            print(f"Waiting {sleep_seconds} seconds because of free-tier rate limit...")
            time.sleep(sleep_seconds)

        return collected[:limit]

    def _safe_request(self, params: Dict[str, Any], max_retries: int = 5) -> httpx.Response:
        if self.use_sorsa:
            body = {"query": params["query"], "order": "popular" if params["queryType"] == "Top" else "latest"}
            if params.get("cursor"):
                body["next_cursor"] = params["cursor"]
            response = httpx.post(
                "https://api.sorsa.io/v3/search-tweets",
                headers=self.headers, json=body, timeout=40,
            )
            response.raise_for_status()
            return response

        for attempt in range(1, max_retries + 1):
            response = httpx.get(
                self.BASE_URL,
                headers=self.headers,
                params=params,
                timeout=40
            )

            if response.status_code == 200:
                return response

            if response.status_code == 429 or response.status_code >= 500:
                wait_time = 6 * attempt
                print(
                    f"Rate limit reached. Waiting {wait_time} seconds "
                    f"before retry {attempt}/{max_retries}..."
                )
                time.sleep(wait_time)
                continue

            raise RuntimeError(
                f"TwitterAPI.io request failed (HTTP {response.status_code})"
            )

        raise RuntimeError(
            "TwitterAPI.io request failed after several retries because of rate limits."
        )

    def _normalize_tweet(self, tweet: Dict[str, Any], search_query: str) -> Dict[str, Any]:
        author = tweet.get("author") or tweet.get("user") or {}

        tweet_id = str(tweet.get("id") or tweet.get("tweet_id") or "")
        username = (
            author.get("userName")
            or author.get("username")
            or author.get("screen_name")
            or ""
        )

        url = tweet.get("url") or ""
        if not url and username and tweet_id:
            url = f"https://x.com/{username}/status/{tweet_id}"

        return {
            "tweet_id": tweet_id,
            "search_query": search_query,
            "username": username,
            "author_name": author.get("name") or author.get("display_name") or "",
            "tweet_text": tweet.get("text") or tweet.get("full_text") or "",
            "tweet_url": url,
            "created_at": tweet.get("createdAt") or tweet.get("created_at") or "",
            "source_language": tweet.get("lang") or tweet.get("language") or "",
            "likes": int(tweet.get("likeCount") or tweet.get("favorite_count") or tweet.get("likes_count") or 0),
            "retweets": int(tweet.get("retweetCount") or tweet.get("retweet_count") or 0),
            "replies": int(tweet.get("replyCount") or tweet.get("reply_count") or 0),
            "quotes": int(tweet.get("quoteCount") or tweet.get("quote_count") or 0),
            "views": int(tweet.get("viewCount") or tweet.get("views") or tweet.get("view_count") or 0),
        }
