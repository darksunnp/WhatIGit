from rich.console import Console
from rich.panel import Panel

from gitweek.models import WeekSummary

BAR_WIDTH = 30

def plural(count,word)-> str:
    if count == 1:
        return f"{count} {word}"
    else:
        return f"{count} {word}s"

def bar(count,max_count,width: int = BAR_WIDTH) -> str:
    if count == 0 or max_count == 0:
        return ""
    blocks = round(count/max_count*width)
    blocks = max(1,blocks)
    return "█"*blocks

def render(summary: WeekSummary,console:Console) -> None:
    first_day = summary.commits_per_day[0].day
    last_day = summary.commits_per_day[-1].day
    console.print(Panel(
        f"{first_day:%a %d %b} to {last_day:%a %d %b}\n {summary.total_commits} | {summary.active_days} of {len(summary.commits_per_day)} days active | {summary.active_repos} \n +{summary.lines_added} / -{summary.lines_deleted} lines | {summary.files_touched} files touched",
        title="Your weekly summery"
    ))