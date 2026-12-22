# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""Private files go to a named place outside every Git repository."""

import subprocess

import pytest
from support import run

from storybook_toolkit import private


@pytest.fixture
def home(tmp_path, monkeypatch):
    path = tmp_path / "factory-private"
    monkeypatch.setenv(private.OVERRIDE, str(path))
    return path


def test_named_workspaces_go_to_the_private_directory(home, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert run("private-dir").stdout.strip() == str(home)
    assert not home.exists()  # asking for the path changes nothing
    book = home / "books" / "2026-12-pip-kite"
    assert str(book) in run("init", "2026-12-pip-kite", "--workspace").stdout
    assert (book / "source-review" / "project.json").is_file() and (book / "progress.md").is_file()
    run("init", "pip-example", "--workspace", "--trial")
    assert (home / "trials" / "pip-example" / "README.md").is_file()
    assert {path.name for path in home.iterdir()} == {"README.md", "books", "reports", "trials"}
    assert [path.name for path in tmp_path.iterdir()] == [home.name]


@pytest.mark.parametrize("name", ["pip-kite", "2026-12-Pip", "2026-12-pip kite"])
def test_a_book_name_starts_with_its_month(home, name):
    assert "2026-12-my-story" in run("init", name, "--workspace", ok=False).stderr
    assert not home.exists()


@pytest.mark.parametrize("options", [[], ["--workspace"]])
def test_projects_are_refused_inside_a_git_repository(home, tmp_path, options):
    repository = tmp_path / "checkout"
    (repository / ".git").mkdir(parents=True)
    target = repository / "projects" / "story"
    assert "inside the Git repository" in run("init", target, *options, ok=False).stderr
    assert not target.parent.exists()


def test_a_worktree_uses_the_directory_beside_the_main_checkout(tmp_path, monkeypatch):
    monkeypatch.delenv(private.OVERRIDE, raising=False)
    for name in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
        monkeypatch.delenv(name, raising=False)
    checkout = tmp_path / "factory"
    worktree = checkout / ".claude" / "worktrees" / "run"

    def git(*command):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t", *command], cwd=checkout, check=True,
                       capture_output=True)

    checkout.mkdir()
    git("init", "-q")
    git("commit", "-q", "--allow-empty", "-m", "start")
    git("worktree", "add", "-q", "-b", "run", str(worktree))
    for root in (checkout, worktree):
        monkeypatch.setattr(private, "__file__", str(root / "src" / "storybook_toolkit" / "private.py"))
        assert private.private_dir() == tmp_path / "factory-private"
