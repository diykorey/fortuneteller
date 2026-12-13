"""Step 71, Bloomberg's headlines for the news guesser (docs/steps/bloomberg-headlines.md)."""

from datetime import UTC, date, datetime
from pathlib import Path

import pytest

import fortuneteller.__main__ as cli
from fortuneteller import sources

NOW = datetime(2026, 12, 2, 21, 0, tzinfo=UTC)


def _feed(*items: tuple[str, str, str]) -> bytes:
    """A reply shaped as Bloomberg's: CDATA titles and summaries, a GMT pubDate per item."""
    body = "".join(
        f"<item><title><![CDATA[{title}]]></title>"
        f"<description><![CDATA[{summary}]]></description>"
        f"<link>https://www.bloomberg.com/news/articles/{title[:5]}</link>"
        f"<pubDate>{when}</pubDate></item>"
        for title, summary, when in items
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
        f"<title><![CDATA[Bloomberg Markets]]></title>{body}</channel></rss>"
    ).encode()


FEEDS = {
    "markets": _feed(
        ("Stocks rise", "Shares\n   gained.", "Wed, 02 Dec 2026 20:00:00 GMT"),
        ("Old news", "From two days ago.", "Mon, 30 Nov 2026 20:00:00 GMT"),
    ),
    "economics": _feed(("Rates hold", "A bank waits.", "Wed, 02 Dec 2026 09:30:00 GMT")),
    "businessweek": _feed(
        ("Asteroid miners", "A mission.", "Tue, 01 Dec 2026 21:00:00 GMT"),
        ("No time", "Undated.", ""),
    ),
}


def test_the_items_of_the_24_hours_are_one_line_each_newest_first(tmp_path: Path) -> None:
    # given three feeds, one item two days old, one with no time and a summary over two lines

    # when the headlines are built at 21:00 GMT on 2026-12-02
    text = cli.bloomberg_headlines(NOW, FEEDS.__getitem__, keep=tmp_path)

    # then the three within the 24 hours, newest first, each with feed, time, summary and link
    assert text.splitlines() == [
        "2026-12-02 20:00 GMT | Markets | Stocks rise | Shares gained."
        " | https://www.bloomberg.com/news/articles/Stock",
        "2026-12-02 09:30 GMT | Economics | Rates hold | A bank waits."
        " | https://www.bloomberg.com/news/articles/Rates",
        "2026-12-01 21:00 GMT | Businessweek | Asteroid miners | A mission."
        " | https://www.bloomberg.com/news/articles/Aster",
    ]
    # and each reply is kept as it came, under New York's date
    assert (tmp_path / "2026-12-02-markets.rss").read_bytes() == FEEDS["markets"]


def test_a_failed_feed_is_left_out_and_named(capsys: pytest.CaptureFixture[str]) -> None:
    # given the economics feed failing
    def fetch(name: str) -> bytes:
        if name == "economics":
            raise sources.BloombergError("Bloomberg economics: TimeoutError")
        return FEEDS[name]

    # when the headlines are built
    text = cli.bloomberg_headlines(NOW, fetch)

    # then the other two feeds' items stay, and the failure is named
    assert len(text.splitlines()) == 2
    assert "Economics" not in text
    assert "Bloomberg economics" in capsys.readouterr().err


def test_no_feed_at_all_says_no_headlines() -> None:
    # given every feed answering with something that is not RSS
    # when the headlines are built
    text = cli.bloomberg_headlines(NOW, lambda name: b"<html>sorry</html")

    # then the prompt says there are none
    assert text == "(no headlines today)"


def test_the_news_prompt_holds_the_headlines_and_the_link_rule() -> None:
    # given a headline line
    line = "2026-12-02 20:00 GMT | Markets | Stocks rise | Shares gained. | https://b.com/x"

    # when the news guesser's prompt is built
    prompt = cli.news_prompt(date(2026, 12, 2), [], "", line)

    # then it lists the headline before the open guesses, with the rule on paywalled links (step
    # 101: a Bloomberg link is never kept, and the old leave to give one is gone)
    assert prompt.index(line) < prompt.index("Guesses still open:")
    assert "a bloomberg.com link is not kept" in prompt
    assert "only where none does" not in prompt


def test_the_news_guessers_rows_carry_news_3() -> None:
    # given the version the evening's news guesser runs under
    # when a guess is kept under it
    rows, _ = cli.keep_guesses(
        '[{"market": "SPY / ES", "direction": "up", "end": "2026-12-31",'
        ' "statement": "US shares end the year higher than today.",'
        ' "reasoning": "' + "Shares rose today on hopes of lower rates. " * 3 + '",'
        ' "tag": "' + cli.GUESS_TAGS[0] + '", "confidence": "low",'
        ' "source": "https://example.com/a"}]',
        [],
        date(2026, 12, 2),
        "1",
        "news",
        cli.NEWS_PROMPT,
        datetime(2026, 12, 2, 16, 0, tzinfo=sources.NEW_YORK),
    )

    # then it carries news-3 (step 101; news-2 from step 71 until then)
    assert [r["prompt"] for r in rows] == ["news-3"]
