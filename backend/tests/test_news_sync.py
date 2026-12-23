from datetime import UTC, datetime

from services.news_sync import _parse_wordpress_feed


def test_parse_wordpress_rss_item_and_remove_promotion_footer() -> None:
    feed = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0"><channel><item>
      <title><![CDATA[Новина &amp; подія]]></title>
      <link>https://ami.lnu.edu.ua/news/sample-post</link>
      <pubDate>Mon, 14 Dec 2026 17:38:47 +0000</pubDate>
      <guid isPermaLink="false">https://ami.lnu.edu.ua/?p=37268</guid>
      <description><![CDATA[
        <p>Основний текст новини.</p>
        <p>Запис <a href="https://ami.lnu.edu.ua/news/sample-post">Новина</a>
        спершу з'явиться на <a href="https://ami.lnu.edu.ua">Факультет</a>.</p>
      ]]></description>
    </item></channel></rss>"""

    posts, errors = _parse_wordpress_feed(feed)

    assert errors == 0
    assert len(posts) == 1
    assert posts[0].title == "Новина & подія"
    assert posts[0].content == "Основний текст новини."
    assert posts[0].published_at == datetime(2026, 12, 14, 17, 38, 47, tzinfo=UTC)
    assert posts[0].source_url == "https://ami.lnu.edu.ua/news/sample-post"
    assert posts[0].external_id == "wp_37268"


def test_parse_wordpress_rss_limits_posts_to_five() -> None:
    items = "".join(
        f"""<item>
          <title>Новина {index}</title>
          <link>https://ami.lnu.edu.ua/news/{index}</link>
          <pubDate>Mon, 14 Dec 2026 17:38:47 +0000</pubDate>
          <guid>https://ami.lnu.edu.ua/?p={index}</guid>
          <description><![CDATA[<p>Текст {index}</p>]]></description>
        </item>"""
        for index in range(1, 8)
    )

    posts, errors = _parse_wordpress_feed(f"<rss version='2.0'><channel>{items}</channel></rss>")

    assert errors == 0
    assert len(posts) == 5
    assert [post.external_id for post in posts] == [
        "wp_1",
        "wp_2",
        "wp_3",
        "wp_4",
        "wp_5",
    ]
