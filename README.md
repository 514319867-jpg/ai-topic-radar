# AI 爆款选题雷达（AI Topic Radar）

一个零依赖的 Python 小工具：抓取公开渠道的 AI 热帖，按热度排成中文选题榜，
每条附上能直接拍、直接写的角度，帮内容创作者每天找选题。

> A zero-dependency Python tool that turns public AI hot posts into a ranked
> Chinese topic list with ready-to-shoot content angles for creators.

## 它解决什么问题

做 AI 内容的人每天最头疼的是选题：热点散在各个平台，英文信息看不过来，
等看到的时候热度已经过去了。这个工具把公开热帖抓回来、打分排序，
输出一份能直接照着拍的清单。

## 快速开始

需要 Python 3.10 或更新版本，不用装任何第三方包。

```bash
git clone https://github.com/514319867-jpg/ai-topic-radar.git
cd ai-topic-radar
python3 -m ai_topic_radar --top 12
```

输出示例（节选）：

```markdown
# AI 爆款选题榜 · 2026-12-14

## 1. GPT-6.3 Astra
- 热度分：5210（1745 赞 · 995 评论）
- 来源：Hacker News · https://openai.com/index/introducing-gpt-6-3-astra/
- 可以这样做：
  - 实测：亲自试一遍它提到的东西，记录真实效果和翻车点
  - 对比：和同类工具/旧版本放一起比，讲清差别在哪
  - 避坑：把评论区吵得最凶的质疑拎出来，逐条验证真假
```

写入文件、自定义关键词：

```bash
python3 -m ai_topic_radar --top 20 --out today.md
python3 -m ai_topic_radar --query "AI video" --query "open source LLM"
```

## 数据来源与诚实原则

- 当前来源：Hacker News 公开热帖（通过 Algolia HN Search API，无需密钥）。
- 点赞、评论数都是来源的真实计数；拿不到的指标不编造。
- 热度分 = 点赞 × 2 + 评论 × 3 + 对数修正，评论权重高，因为吵起来的话题更值得做。

## 路线图

- [ ] 接入更多公开来源（GitHub Trending、Product Hunt、X 公开热帖聚合）
- [ ] 中文标题翻译与一句话“为什么火”
- [ ] 每天定时生成榜单并归档
- [ ] 网页版看板（苹果 iOS 风格）

## 参与贡献

欢迎提 Issue 和 PR：新数据源、更好的打分方式、角度模板都可以。
跑测试：

```bash
python3 -m unittest discover -s tests -v
```

## 许可证

MIT，见 [LICENSE](LICENSE)。
