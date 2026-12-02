from dataclasses import dataclass
from datetime import datetime,date


@dataclass(frozen=True)
class FileChange:
    path: str
    added: int
    deleted: int
    binary: bool


@dataclass(frozen=True)
class Commit:
    repo: str
    sha: str
    author_name: str
    author_email: str
    authored_at: datetime
    subject: str
    files: tuple[FileChange, ...]

@dataclass(frozen=True)
class DayCount:
    day: date
    commits : int


@dataclass(frozen=True)
class Weeksummary:
    start: datetime
    end : datetime
    total_commits : int
    active_repos : int
    active_days: int
    lines_added : int
    lines_deleted : int
    files_touched : int
    commits_per_day: tuple[DayCount,...]
    busiest_day : date | None


