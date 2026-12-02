from datetime import date, datetime, timedelta

from gitweek.models import Commit, DayCount, Weeksummary


def filter_by_author(commits,emails) -> list[Commit]:
    temp = []
    for email in emails:
        temp.append(email.lower())
    final_commits = []
    for commit in commits:
        if commit.author_email.lower() in temp:
            final_commits.append(commit)
    return final_commits


def summarize(commits,start,end) -> Weeksummary:
    total_commits = len(commits)
    lines_added = 0
    lines_deleted = 0
    files_touched = set()
    active_repos = set()
    for commit in commits:
        active_repos.add(commit.repo)
        for change in commit.files:
            files_touched.add((commit.repo,change.path))
            lines_added += change.added
            lines_deleted += change.deleted

    commits_per_day = _count_per_day(commits, start, end)
    active_days = 0
    for day_count in commits_per_day:
        if day_count.commits > 0:
            active_days += 1

    return Weeksummary(
        start=start,
        end=end,
        total_commits=total_commits,
        active_repos=len(active_repos),
        active_days=active_days,
        lines_added=lines_added,
        lines_deleted=lines_deleted,
        files_touched=len(files_touched),
        commits_per_day=commits_per_day,
        busiest_day=_busiest_day(commits_per_day),
    )


def _count_per_day(
    commits: list[Commit], start: datetime, end: datetime
) -> tuple[DayCount, ...]:
    counts: dict[date, int] = {}
    for day in _days_in_window(start, end):
        counts[day] = 0
    for commit in commits:
        day = commit.authored_at.astimezone(start.tzinfo).date()
        if day in counts:
            counts[day] += 1
    per_day = []
    for day, number in counts.items():
        per_day.append(DayCount(day=day, commits=number))
    return tuple(per_day)


def _days_in_window(start: datetime, end: datetime) -> list[date]:
    day = start.date()
    last = (end - timedelta(microseconds=1)).date()
    days = []
    while day <= last:
        days.append(day)
        day += timedelta(days=1)
    return days

def _busiest_day(per_day: tuple[DayCount, ...]) -> date | None:
    best_day = None
    best_count = 0
    for day_count in per_day:
        if day_count.commits > best_count:
            best_day = day_count.day
            best_count = day_count.commits
    return best_day
