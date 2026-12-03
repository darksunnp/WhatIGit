"""Tests for render/terminal.py: the Rich output people see."""

import io
import re
from datetime import date, datetime, timedelta, timezone

from rich.console import Console

from gitweek.models import DayCount, WeekSummary
from gitweek.render.terminal import bar, plural, render

TZ = timezone(timedelta(hours=5, minutes=30))
DAYS = [date(2026, 11, day) for day in range(20, 27)]  # Fri 20 .. Thu 26
LABELS = ["Fri 20", "Sat 21", "Sun 22", "Mon 23", "Tue 24", "Wed 25", "Thu 26"]


def make_summary(
    counts: list[int],
    *,
    busiest_day: date | None = None,
    active_repos: int = 1,
    lines_added: int = 16,
    lines_deleted: int = 7,
    files_touched: int = 3,
) -> WeekSummary:
    per_day = tuple(DayCount(day=day, commits=n) for day, n in zip(DAYS, counts, strict=True))
    return WeekSummary(
        start=datetime(2026, 11, 20, tzinfo=TZ),
        end=datetime(2026, 11, 26, 15, 30, tzinfo=TZ),
        total_commits=sum(counts),
        active_repos=active_repos,
        active_days=sum(1 for n in counts if n > 0),
        lines_added=lines_added,
        lines_deleted=lines_deleted,
        files_touched=files_touched,
        commits_per_day=per_day,
        busiest_day=busiest_day,
    )


# Sat 21 has 1 commit, Mon 23 has 2, every other day has 0.
NORMAL_WEEK = make_summary([0, 1, 0, 2, 0, 0, 0], busiest_day=DAYS[3])
EMPTY_WEEK = make_summary([0] * 7, active_repos=0, lines_added=0, lines_deleted=0, files_touched=0)


def render_text(summary: WeekSummary) -> str:
    """Render into a fake 80-column terminal and return the plain text."""
    console = Console(file=io.StringIO(), record=True, width=80)
    render(summary, console)
    return console.export_text()


def chart_row(text: str, label: str) -> tuple[int, int]:
    """Find the chart row for a day like "Mon 23"; return (blocks in its bar, count)."""
    pattern = rf"^[^\w]*{label}\s+(█*)\s*(\d+)\D*$"
    match = re.search(pattern, text, flags=re.MULTILINE)
    assert match is not None, f"no chart row for {label!r} in:\n{text}"
    return len(match.group(1)), int(match.group(2))


# Part B: small helpers


def test_plural() -> None:
    assert plural(0, "commit") == "0 commits"
    assert plural(1, "commit") == "1 commit"
    assert plural(12, "commit") == "12 commits"


def test_bar_scales_to_the_biggest_day() -> None:
    assert bar(4, 4, width=10) == "█" * 10
    assert bar(2, 4, width=10) == "█" * 5


def test_bar_is_empty_for_zero() -> None:
    assert bar(0, 4, width=10) == ""
    assert bar(0, 0, width=10) == ""


def test_bar_never_hides_a_day_with_commits() -> None:
    # 1 out of 100 rounds down to 0 blocks, but a day with commits must still show.
    assert bar(1, 100, width=10) == "█"


def test_bar_default_width_is_30() -> None:
    assert bar(5, 5) == "█" * 30


# Part C: header panel


def test_header_shows_title_and_date_range() -> None:
    text = render_text(NORMAL_WEEK)
    assert "gitweek" in text
    assert "Fri 20 Nov to Thu 26 Nov 2026" in text


def test_header_shows_totals() -> None:
    text = render_text(make_summary([0, 1, 0, 2, 0, 0, 0], busiest_day=DAYS[3], active_repos=2))
    assert "3 commits" in text
    assert "2 of 7 days active" in text
    assert "2 repos" in text
    assert "+16 / -7 lines" in text
    assert "3 files touched" in text


def test_header_uses_singular_words_for_one() -> None:
    text = render_text(make_summary([0, 1, 0, 0, 0, 0, 0], busiest_day=DAYS[1], files_touched=1))
    assert "1 commits" not in text
    assert "1 repos" not in text
    assert "1 file touched" in text


# Part D: chart and busiest day


def test_chart_has_one_row_per_day_with_its_count() -> None:
    text = render_text(NORMAL_WEEK)
    counts = [chart_row(text, label)[1] for label in LABELS]
    assert counts == [0, 1, 0, 2, 0, 0, 0]


def test_chart_bars_scale_to_the_busiest_day() -> None:
    text = render_text(NORMAL_WEEK)
    blocks = [chart_row(text, label)[0] for label in LABELS]
    assert blocks == [0, 15, 0, 30, 0, 0, 0]


def test_busiest_day_line() -> None:
    assert "Busiest day: Mon 23 Nov (2 commits)" in render_text(NORMAL_WEEK)


# Part E: empty week


def test_empty_week_shows_a_friendly_message() -> None:
    text = render_text(EMPTY_WEEK)
    assert "0 commits" in text
    assert "No commits in this window" in text
    assert "Busiest day" not in text


def test_empty_week_still_shows_seven_zero_rows() -> None:
    text = render_text(EMPTY_WEEK)
    rows = [chart_row(text, label) for label in LABELS]
    assert rows == [(0, 0)] * 7
