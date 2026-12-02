from gitweek.models import Commit
from gitweek.models import Weeksummary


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
    commits_per_day = ()
    active_days= 0
    for commit in commits:
        active_repos.add(commit.repo)
        for change in commit.files:
            files_touched.add((commit.repo,change.path))
            lines_added += change.added
            lines_deleted += change.deleted
    busiest_day = None
    return Weeksummary(start,end,total_commits,len(active_repos),active_days,lines_added,lines_deleted,len(files_touched),commits_per_day,busiest_day)
    





