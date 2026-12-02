"""Tests for stats.py: pure functions that turn commits into numbers."""

from collections.abc import Iterable
from datetime import date, datetime, timedelta, timezone

from gitweek.models import Commit, DayCount, FileChange
from gitweek.stats import filter_by_author, summarize

TZ = timezone(timedelta(hours=5, minutes=30))
START = datetime(2026, 11, 20, tzinfo=TZ)  # Friday, midnight
END = datetime(2026, 11, 26, 15, 30, tzinfo=TZ)  # Thursday afternoon ("now")
DAYS = [date(2026, 11, day) for day in range(20, 27)]  # Fri 20 .. Thu 26


def make_commit(
    when: str,
    *,
    files: Iterable[FileChange] = (),
    email: str = "ada@example.com",
    repo: str = "/code/demo",
    sha: str = "abc123",
) -> Commit:
    return Commit(
        repo=repo,
        sha=sha,
        author_name="Ada Lovelace",
        author_email=email,
        authored_at=datetime.fromisoformat(when),
        subject="work",
        files=tuple(files),
    )


def fc(path: str, added: int = 0, deleted: int = 0, binary: bool = False) -> FileChange:
    return FileChange(path=path, added=added, deleted=deleted, binary=binary)


# Part B: filter_by_author


def test_filter_keeps_only_my_commits() -> None:
    mine = make_commit("2026-11-21T10:00+05:30", email="ada@example.com", sha="1")
    theirs = make_commit("2026-11-21T11:00+05:30", email="bob@example.com", sha="2")
    assert filter_by_author([mine, theirs], ["ada@example.com"]) == [mine]


def test_filter_ignores_letter_case() -> None:
    commit = make_commit("2026-11-21T10:00+05:30", email="Ada@Example.COM")
    assert filter_by_author([commit], ["ada@example.com"]) == [commit]
    assert filter_by_author([commit], ["ADA@EXAMPLE.COM"]) == [commit]


def test_filter_accepts_several_emails_including_github_noreply() -> None:
    work = make_commit("2026-11-21T10:00+05:30", email="ada@example.com", sha="1")
    github = make_commit(
        "2026-11-21T11:00+05:30", email="12345+ada@users.noreply.github.com", sha="2"
    )
    other = make_commit("2026-11-21T12:00+05:30", email="bob@example.com", sha="3")
    emails = ["ada@example.com", "12345+ada@users.noreply.github.com"]
    assert filter_by_author([work, github, other], emails) == [work, github]


# Part C: totals


def test_empty_week_has_zero_totals() -> None:
    summary = summarize([], START, END)
    assert summary.total_commits == 0
    assert summary.active_repos == 0
    assert summary.lines_added == 0
    assert summary.lines_deleted == 0
    assert summary.files_touched == 0


def test_window_is_stored_on_the_summary() -> None:
    summary = summarize([], START, END)
    assert summary.start == START
    assert summary.end == END


def test_totals() -> None:
    commits = [
        make_commit(
            "2026-11-21T10:00+05:30",
            files=[fc("a.py", 10, 2), fc("logo.png", binary=True)],
        ),
        make_commit(
            "2026-11-22T10:00+05:30",
            files=[fc("a.py", 5, 5), fc("b.py", 1, 0)],
        ),
    ]
    summary = summarize(commits, START, END)
    assert summary.total_commits == 2
    assert summary.active_repos == 1
    assert summary.lines_added == 16
    assert summary.lines_deleted == 7
    # a.py is in both commits but counts once: a.py, logo.png, b.py.
    assert summary.files_touched == 3


def test_same_path_in_two_repos_counts_as_two_files() -> None:
    commits = [
        make_commit("2026-11-21T10:00+05:30", repo="/code/one", files=[fc("README.md", 1)]),
        make_commit("2026-11-21T11:00+05:30", repo="/code/two", files=[fc("README.md", 1)]),
    ]
    summary = summarize(commits, START, END)
    assert summary.files_touched == 2
    assert summary.active_repos == 2


# Part D: commits per day


def test_empty_week_still_has_seven_zero_days() -> None:
    summary = summarize([], START, END)
    assert summary.commits_per_day == tuple(DayCount(day=day, commits=0) for day in DAYS)
    assert summary.active_days == 0
    assert summary.busiest_day is None


def test_commits_per_day() -> None:
    commits = [
        make_commit("2026-11-21T10:00+05:30"),
        make_commit("2026-11-21T18:00+05:30"),
        make_commit("2026-11-23T09:00+05:30"),
    ]
    summary = summarize(commits, START, END)
    assert [d.day for d in summary.commits_per_day] == DAYS
    assert [d.commits for d in summary.commits_per_day] == [0, 2, 0, 1, 0, 0, 0]
    assert summary.active_days == 2


def test_day_is_picked_in_the_window_time_zone() -> None:
    # 23:30 on the 20th at -07:00 is 12:00 on the 21st at +05:30.
    summary = summarize([make_commit("2026-11-20T23:30-07:00")], START, END)
    assert [d.commits for d in summary.commits_per_day] == [0, 1, 0, 0, 0, 0, 0]


def test_busiest_day() -> None:
    commits = [
        make_commit("2026-11-21T10:00+05:30"),
        make_commit("2026-11-23T09:00+05:30"),
        make_commit("2026-11-23T15:00+05:30"),
    ]
    assert summarize(commits, START, END).busiest_day == date(2026, 11, 23)


def test_busiest_day_tie_goes_to_the_earlier_day() -> None:
    commits = [
        make_commit("2026-11-24T10:00+05:30"),
        make_commit("2026-11-22T10:00+05:30"),
    ]
    assert summarize(commits, START, END).busiest_day == date(2026, 11, 22)


def test_week_ending_exactly_at_midnight_has_seven_days() -> None:
    # A --last-week style window: Mon 00:00 up to (not including) the next Mon 00:00.
    start = datetime(2026, 11, 16, tzinfo=TZ)
    end = datetime(2026, 11, 23, tzinfo=TZ)
    summary = summarize([], start, end)
    assert [d.day for d in summary.commits_per_day] == [
        date(2026, 11, day) for day in range(16, 23)
    ]
