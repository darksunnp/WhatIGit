from rich.console import Console
from rich.panel import Panel

from gitweek.models import WeekSummary

BAR_WIDTH = 30


def plural(count, word) -> str:
    if count == 1:
        return f"{count} {word}"
    else:
        return f"{count} {word}s"


def bar(count, max_count, width: int = BAR_WIDTH) -> str:
    if count == 0 or max_count == 0:
        return ""
    blocks = round(count / max_count * width)
    blocks = max(1, blocks)
    return "█" * blocks


def render(summary: WeekSummary, console: Console) -> None:
    first_day = summary.commits_per_day[0].day
    last_day = summary.commits_per_day[-1].day
    lines = [
        f"{first_day:%a %d %b} to {last_day:%a %d %b %Y}",
        f"{plural(summary.total_commits, 'commit')} | "
        f"{summary.active_days} of {len(summary.commits_per_day)} days active | "
        f"{plural(summary.active_repos, 'repo')}",
        f"+{summary.lines_added} / -{summary.lines_deleted} lines | "
        f"{plural(summary.files_touched, 'file')} touched",
    ]
    console.print(Panel("\n".join(lines), title="gitweek"))
    if summary.total_commits == 0:
        console.print("No commits in this window.")
    temp = []
    for per_day in summary.commits_per_day:
        temp.append(per_day.commits)
    busiest_day = max(temp)
    for per_day in summary.commits_per_day:
        row_bar = bar(per_day.commits, busiest_day)
        console.print(
            f"  {per_day.day:%a %d}  [green]{row_bar:<{BAR_WIDTH}}[/green]  {per_day.commits}"
        )

    if summary.busiest_day is not None:
        busy_day_count = 0
        for per_day in summary.commits_per_day:
            if per_day.day == summary.busiest_day:
                busy_day_count = per_day.commits
        console.print(
            f"Busiest day: {summary.busiest_day:%a %d %b} ({plural(busy_day_count, 'commit')})"
        )
