# Author: Hershal Pandya — https://www.linkedin.com/in/hershalpandya/
"""Exercise the checkout workflow export through the public CLI."""

from pathlib import Path
import re

from support import run

REPOSITORY = Path(__file__).resolve().parents[1]
FIRST_PARTY = ("create-storybook", "french-cp-text", "storybook-image", "journaling", "orchestrate", "pickup-issue", "consistency-auditor",
               "harden", "human-replacement")


def broken_links(document):
    """Relative Markdown links from a document to a missing file or heading."""
    broken = []
    for link in re.findall(r"\]\(([^)\s]+)\)", document.read_text(encoding="utf-8")):
        name, _, heading = link.partition("#")
        if "://" in link:
            continue
        target = document.parent / name if name else document
        found = target.exists()
        if found and heading:
            titles = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.MULTILINE)
            found = heading in {re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-") for title in titles}
        if not found:
            broken.append(f"{document.name}: {link}")
    return broken


def test_export_preserves_product_guides_and_refuses_overwrite(tmp_path):
    target = tmp_path / "export"
    assert "skills/create-storybook/SKILL.md" in run("export-workflow", target).stdout
    for relative, source in (
        ("skills/create-storybook/SKILL.md", ".agents/skills/create-storybook/SKILL.md"),
        ("skills/orchestrate/SKILL.md", ".agents/skills/orchestrate/SKILL.md"),
        ("skills/storybook-image/SKILL.md", ".agents/skills/storybook-image/SKILL.md"),
        ("agent-instructions/codex.md", "agent-instructions/codex.md"),
        ("docs/EDITIONS.md", "docs/EDITIONS.md"),
        ("LICENSE", "LICENSE"),
        ("THIRD-PARTY-NOTICES.md", "THIRD-PARTY-NOTICES.md"),
    ):
        assert (target / relative).read_bytes() == (REPOSITORY / source).read_bytes()
    assert {path.name for path in (target / "skills").iterdir()} == {"create-storybook", "french-cp-text", "storybook-image", "journaling",
                                                                      "orchestrate"}
    # The exported skills must work without the rest of the checkout.
    text = "".join(skill.read_text(encoding="utf-8") for skill in (target / "skills").glob("*/SKILL.md"))
    assert [guide for guide in set(re.findall(r"docs/[\w-]+\.md", text)) if not (target / guide).is_file()] == []
    assert [link for skill in (target / "skills").glob("*/SKILL.md") for link in broken_links(skill)] == []

    marker = target / "keep"
    marker.write_text("user data", encoding="utf-8")
    assert "already exists" in run("export-workflow", target, ok=False).stderr
    assert marker.read_text(encoding="utf-8") == "user data"


def test_agent_guides_and_first_party_skills_link_to_existing_files():
    documents = [REPOSITORY / name for name in ("AGENTS.md", "CONTRIBUTING.md", "README.md")]
    documents += [REPOSITORY / ".agents/skills" / name / "SKILL.md" for name in FIRST_PARTY]
    assert [link for document in documents for link in broken_links(document)] == []
