import unittest

from ai_topic_radar.radar import Topic, render_markdown, suggest_angles


class TopicTest(unittest.TestCase):
    def test_heat_rewards_discussion(self):
        quiet = Topic(title="a", url="https://example.com/a", points=100, comments=0)
        discussed = Topic(title="b", url="https://example.com/b", points=100, comments=50)
        self.assertGreater(discussed.heat, quiet.heat)

    def test_angles_are_actionable(self):
        topic = Topic(title="New Model", url="https://example.com")
        angles = suggest_angles(topic)
        self.assertEqual(len(angles), 3)
        self.assertIn("New Model", angles[0])

    def test_render_markdown(self):
        topic = Topic(
            title="AI Agent Ships",
            url="https://example.com/agent",
            points=321,
            comments=45,
            angles=suggest_angles(Topic(title="AI Agent Ships", url="x")),
        )
        text = render_markdown([topic], top=12)
        self.assertIn("AI 爆款选题榜", text)
        self.assertIn("321 赞", text)
        self.assertIn("https://example.com/agent", text)


if __name__ == "__main__":
    unittest.main()
