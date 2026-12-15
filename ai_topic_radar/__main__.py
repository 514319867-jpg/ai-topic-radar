"""Command line entry: python -m ai_topic_radar [--top 12] [--out file.md]"""

from __future__ import annotations

import argparse
import sys

from .radar import DEFAULT_QUERIES, collect_topics, render_markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ai-topic-radar",
        description="抓取公开 AI 热帖，生成中文爆款选题榜（Markdown）。",
    )
    parser.add_argument("--top", type=int, default=12, help="输出前几条，默认 12")
    parser.add_argument("--out", default="", help="写入文件路径，不填则打印到屏幕")
    parser.add_argument(
        "--query",
        action="append",
        dest="queries",
        help="自定义关键词，可重复传；不传则用默认 AI 关键词组",
    )
    args = parser.parse_args(argv)

    queries = tuple(args.queries) if args.queries else DEFAULT_QUERIES
    try:
        topics = collect_topics(queries)
    except Exception as exc:  # network errors should be readable, not a traceback
        print(f"抓取失败：{exc}", file=sys.stderr)
        return 1

    if not topics:
        print("没有抓到选题，换个关键词再试。", file=sys.stderr)
        return 1

    markdown = render_markdown(topics, top=args.top)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(markdown)
        print(f"已写入 {args.out}（共 {min(args.top, len(topics))} 条）")
    else:
        print(markdown)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
