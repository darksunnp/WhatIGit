from typing import Annotated
import typer
from rich.console import Console
from datetime import datetime

from gitweek.models import WeekSummary
from gitweek.git import repo_root,global_email,collect
from gitweek.errors import GitweekError
from gitweek.render.terminal import render
from gitweek.window import last_7_days
from gitweek.stats import filter_by_author,summarize


app = typer.Typer(add_completion=False)

def build_summary(path:str) -> WeekSummary:
    repo = repo_root(path)
    email = global_email()
    if email is None:
        raise GitweekError('No email set. Run: git config --global user.email "you@example.com"')
    start,end = last_7_days(datetime.now().astimezone())
    commits = filter_by_author(collect(repo,start,end),[email])
    return summarize(commits,start,end)

@app.command()
def main(
        path: Annotated[str, typer.Argument(help="A git repo or a folder inside one.")] = ("."),
        debug: Annotated[bool,typer.Option("--debug",help="show full error details")] = False
) -> None:
    summary = build_summary(path)
    render(summary,Console())
    