"""Tests for cli.py: the `gitweek` command from start to finish."""

import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from typer.testing import CliRunner

from gitweek.cli import app
from gitweek.errors import GitweekError

runner = CliRunner()


def days_ago(days: int) -> str:
    """An author date `days` days before right now, as git accepts it."""
    return (datetime.now(UTC) - timedelta(days=days)).isoformat(timespec="seconds")


@pytest.fixture
def my_email() -> str:
    """Set user.email in the (isolated) global git config, like a real user has."""
    subprocess.run(["git", "config", "--global", "user.email", "ada@example.com"], check=True)
    return "ada@example.com"


# Part B: the happy path


def test_shows_a_summary_for_a_repo(repo, my_email) -> None:
    repo.commit("feat: yesterday's work", {"a.py": "1\n"}, date=days_ago(1))
    result = runner.invoke(app, [str(repo.path)])
    assert result.exit_code == 0, result.output
    assert "gitweek" in result.output
    assert "1 commit" in result.output


def test_only_my_commits_count(repo, my_email) -> None:
    repo.commit("mine", {"a.py": "1\n"}, date=days_ago(1))
    repo.commit("theirs", {"b.py": "1\n"}, date=days_ago(1), email="bob@example.com")
    result = runner.invoke(app, [str(repo.path)])
    assert result.exit_code == 0, result.output
    assert "1 commit" in result.output
    assert "2 commits" not in result.output


def test_old_commits_do_not_count(repo, my_email) -> None:
    repo.commit("last month", {"a.py": "1\n"}, date=days_ago(30))
    repo.commit("yesterday", {"a.py": "2\n"}, date=days_ago(1))
    result = runner.invoke(app, [str(repo.path)])
    assert "1 commit" in result.output


def test_default_path_is_the_current_folder(repo, my_email, monkeypatch) -> None:
    repo.commit("work", {"a.py": "1\n"}, date=days_ago(1))
    monkeypatch.chdir(repo.path)
    result = runner.invoke(app, [])
    assert result.exit_code == 0, result.output
    assert "1 commit" in result.output


def test_a_folder_inside_a_repo_works(repo, my_email) -> None:
    repo.commit("work", {"src/a.py": "1\n"}, date=days_ago(1))
    result = runner.invoke(app, [str(repo.path / "src")])
    assert result.exit_code == 0, result.output
    assert "1 commit" in result.output


def test_quiet_week_is_not_an_error(repo, my_email) -> None:
    repo.commit("last month", {"a.py": "1\n"}, date=days_ago(30))
    result = runner.invoke(app, [str(repo.path)])
    assert result.exit_code == 0, result.output
    assert "No commits in this window" in result.output


def test_fresh_repo_is_not_an_error(repo, my_email) -> None:
    result = runner.invoke(app, [str(repo.path)])
    assert result.exit_code == 0, result.output
    assert "0 commits" in result.output


# Part C: friendly errors


def test_not_a_repo_is_a_friendly_error(tmp_path: Path, my_email) -> None:
    plain = tmp_path / "plain"
    plain.mkdir()
    result = runner.invoke(app, [str(plain)])
    assert result.exit_code == 1
    assert "git repository" in result.output
    assert "Traceback" not in result.output


def test_missing_email_tells_you_how_to_set_it(repo) -> None:
    # No my_email fixture here, so the global git config has no user.email.
    result = runner.invoke(app, [str(repo.path)])
    assert result.exit_code == 1
    assert "git config --global user.email" in result.output


def test_debug_flag_shows_the_real_error(tmp_path: Path, my_email) -> None:
    plain = tmp_path / "plain"
    plain.mkdir()
    result = runner.invoke(app, [str(plain), "--debug"])
    assert result.exit_code == 1
    assert isinstance(result.exception, GitweekError)


# Part D: output that is piped or saved to a file


def test_output_survives_a_non_utf8_pipe(repo, my_email) -> None:
    # On Windows, piped output uses an old encoding (cp1252) that has no "█".
    # We force that encoding here so the test catches the crash on every OS.
    repo.commit("work", {"a.py": "1\n"}, date=days_ago(1))
    env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
    result = subprocess.run(
        [sys.executable, "-c", "from gitweek.cli import app; app()", str(repo.path)],
        capture_output=True,
        env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8", errors="replace")
    assert "1 commit" in result.stdout.decode("utf-8")
