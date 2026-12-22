# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""The private directory beside the checkout: where books, notes and trial runs live, outside any Git repository."""

import os
from pathlib import Path
import re

from .store import ProjectError, require

OVERRIDE = "STORYBOOK_PRIVATE_DIR"
BOOK_NAME = re.compile(r"\d{4}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*")
TRIAL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
RULES = """# Private Storybook Factory files

This directory is not a Git repository and has no other copy. Back it up yourself.

| Path | What goes there |
| --- | --- |
| `books/YYYY-MM-short-name/` | One directory per book, named for the month it began. It holds everything that belongs to that book; its own `README.md` is the file map. |
| `reports/` | Toolkit notes that belong to no single book: `reports/learnings/`, audits, handoffs and `private-terms.txt`. |
| `trials/` | Example and test runs. Everything here can be made again, so it can be deleted. |

Rules:

1. Create a book with `storybook init YYYY-MM-short-name --workspace` and a trial with `storybook init NAME --workspace --trial`.
2. Keep a book's recordings, notes and reports inside that book's directory.
3. Keep this directory out of every Git repository, and keep `git init` out of it.
4. Agents never delete or overwrite anything under `books/` or `reports/`. The owner decides what goes.
"""


def main_checkout():
    """The toolkit's main checkout, also when this code runs from one of its worktrees; None when not in Git."""
    root = Path(__file__).resolve().parents[2]
    marker = root / ".git"
    if marker.is_dir():
        return root
    if not marker.is_file():
        return None
    # A worktree's .git file names its private Git directory, whose commondir file leads to the main one.
    git_dir = root / marker.read_text(encoding="utf-8").partition("gitdir:")[2].strip()
    common = git_dir / "commondir"
    if not common.is_file():
        return root
    return (git_dir / common.read_text(encoding="utf-8").strip()).resolve().parent


def private_dir():
    override = os.environ.get(OVERRIDE)
    if override:
        path = Path(override).expanduser()
        require(path.is_absolute(), f"{OVERRIDE} must be an absolute path")
        return path
    checkout = main_checkout()
    return checkout.parent / f"{checkout.name}-private" if checkout else Path.home() / "storybookfactory-private"


def outside_git(path):
    """Refuse a location inside a Git repository, where cleanup or a commit could take private files."""
    resolved = path.resolve()
    for parent in (resolved, *resolved.parents):
        if (parent / ".git").exists():
            raise ProjectError(f"{path} is inside the Git repository {parent}. Private files stay outside Git. Give a "
                               f"name such as 2026-12-my-story to use {private_dir()}, or set {OVERRIDE}")
    return path


def location(path, workspace=False, trial=False):
    """Resolve an init target. A workspace given as a bare name goes to its place in the private directory."""
    if not workspace:
        require(not trial, "--trial needs --workspace")
        return outside_git(path)
    if path.is_absolute() or len(path.parts) != 1 or path.name in ("", ".."):
        require(not trial, "Give a trial a name, not a path")
        return outside_git(path)
    pattern, folder, example = (TRIAL_NAME, "trials", "pip-example") if trial else (BOOK_NAME, "books", "2026-12-my-story")
    require(pattern.fullmatch(path.name), f"Name it in lower-case words joined by hyphens, like {example}")
    root = outside_git(private_dir())
    for name in ("books", "reports", "trials"):
        (root / name).mkdir(mode=0o700, parents=True, exist_ok=True)
    if not (root / "README.md").exists():
        (root / "README.md").write_text(RULES, encoding="utf-8")
    return root / folder / path.name


def register(subparsers):
    p = subparsers.add_parser("private-dir", help="Print the private directory for books, notes and trials")
    p.set_defaults(func=lambda args: print(private_dir()))
