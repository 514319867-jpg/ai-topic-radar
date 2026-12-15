"""Core logic for AI Topic Radar.

The tool reads public Hacker News stories about AI through the Algolia
HN Search API (no API key required), scores them by points and comments,
and renders a ranked Markdown topic list with content angles for creators.

Only the Python standard library is used, so it runs anywhere Python 3.10+
is available.
"""

from __future__ import annotations

import json
import math
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone

HN_SEARCH_URL = "https://hn.algolia.com/api/v1/search_by_date"

DEFAULT_QUERIES = ("AI", "LLM", "OpenAI", "Claude", "Gemini", "AI agent")


@dataclass
class Topic:
    title: str
    url: str
    points: int = 0
    comments: int = 0
    author: str = ""
    created_at: str = ""
    source: str = "Hacker News"
    angles: list[str] = field(default_factory=list)

    @property
    def heat(self) -> int:
        """Heat score: points weigh most, comments show discussion depth."""
        return int(self.points * 2 + self.comments * 3 + math.log1p(self.points) * 10)


def fetch_hn_topics(
    query: str, limit: int = 20, timeout: int = 15, days: int = 7
) -> list[Topic]:
    """Fetch Hacker News stories from the last `days` days matching one query."""
    since = int(time.time()) - days * 24 * 3600
    params = urllib.parse.urlencode(
        {
            "query": query,
            "tags": "story",
            "hitsPerPage": limit,
            "numericFilters": f"created_at_i>{since}",
        }
    )
    request = urllib.request.Request(
        f"{HN_SEARCH_URL}?{params}",
        headers={"User-Agent": "ai-topic-radar/0.1 (+https://github.com)"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))

    topics: list[Topic] = []
    for hit in payload.get("hits", []):
        title = (hit.get("title") or "").strip()
        if not title:
            continue
        url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
        topics.append(
            Topic(
                title=title,
                url=url,
                points=int(hit.get("points") or 0),
                comments=int(hit.get("num_comments") or 0),
                author=hit.get("author") or "",
                created_at=hit.get("created_at") or "",
            )
        )
    return topics


def collect_topics(
    queries: tuple[str, ...] = DEFAULT_QUERIES, limit_per_query: int = 20
) -> list[Topic]:
    """Fetch several queries, de-duplicate by URL, and rank by heat."""
    seen: dict[str, Topic] = {}
    for query in queries:
        for topic in fetch_hn_topics(query, limit=limit_per_query):
            existing = seen.get(topic.url)
            if existing is None or topic.heat > existing.heat:
                seen[topic.url] = topic
    ranked = sorted(seen.values(), key=lambda t: t.heat, reverse=True)
    for topic in ranked:
        topic.angles = suggest_angles(topic)
    return ranked


def suggest_angles(topic: Topic) -> list[str]:
    """Template content angles a creator can shoot or write directly."""
    return [
        f"实测：亲自试一遍「{topic.title}」提到的东西，记录真实效果和翻车点",
        "对比：和同类工具/旧版本放一起比，讲清差别在哪、谁更适合普通人",
        "避坑：把评论区吵得最凶的质疑拎出来，逐条验证真假",
    ]


def render_markdown(topics: list[Topic], top: int = 12) -> str:
    """Render the ranked list as a Chinese Markdown选题榜."""
    today = datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d")
    lines = [
        f"# AI 爆款选题榜 · {today}",
        "",
        "数据来源：Hacker News 公开热帖（点赞/评论为真实计数）。",
        "",
    ]
    for rank, topic in enumerate(topics[:top], start=1):
        lines.append(f"## {rank}. {topic.title}")
        lines.append("")
        lines.append(
            f"- 热度分：{topic.heat}（{topic.points} 赞 · {topic.comments} 评论）"
        )
        lines.append(f"- 来源：{topic.source} · {topic.url}")
        if topic.created_at:
            lines.append(f"- 发布时间：{topic.created_at}")
        lines.append("- 可以这样做：")
        for angle in topic.angles:
            lines.append(f"  - {angle}")
        lines.append("")
    return "\n".join(lines)
