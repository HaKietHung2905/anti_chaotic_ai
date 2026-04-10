#!/usr/bin/env python3
"""
Scaffold a new skill interactively.
Usage: python scripts/new_skill.py <skill-name>
       python scripts/new_skill.py my-new-skill
       python scripts/new_skill.py my-new-skill --path .agent/skills
"""
from __future__ import annotations
import os
import sys
import re
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SKILLS_PATH = ROOT / ".agent" / "skills"

SKILL_MD_TEMPLATE = """\
---
name: {name}
description: >
  TODO: Describe when to use this skill in 1-2 sentences.
  Include trigger keywords: keyword1, keyword2, keyword3.
license: MIT
metadata:
  author: your-github-username
  version: "1.0"
---

# {title} Standards

## Overview

TODO: What does this skill help with?

## Workflow

1. Step one
2. Step two
3. Step three

## Standards

- Standard one
- Standard two

## See Also

- `references/` — detailed reference docs
- `assets/` — templates and boilerplate
"""

GITKEEP = ""  # empty file


def validate_name(name: str) -> str:
    """Validate and normalize skill name."""
    name = name.lower().strip()
    if not re.match(r"^[a-z0-9][a-z0-9-]*[a-z0-9]$", name):
        raise ValueError(
            f"Invalid skill name '{name}'. "
            "Must be lowercase alphanumeric with hyphens (no leading/trailing hyphens)."
        )
    if "--" in name:
        raise ValueError("Skill name cannot contain consecutive hyphens.")
    if len(name) > 64:
        raise ValueError("Skill name must be 64 characters or fewer.")
    return name


def scaffold_skill(name: str, skills_path: Path) -> None:
    skill_dir = skills_path / name

    if skill_dir.exists():
        print(f"❌ Skill '{name}' already exists at: {skill_dir}")
        sys.exit(1)

    # Create directory structure
    subdirs = ["scripts", "references", "assets"]
    for sub in subdirs:
        (skill_dir / sub).mkdir(parents=True, exist_ok=True)
        (skill_dir / sub / ".gitkeep").write_text(GITKEEP)

    # Write SKILL.md
    skill_md = skill_dir / "SKILL.md"
    skill_md.write_text(
        SKILL_MD_TEMPLATE.format(
            name=name,
            title=name.replace("-", " ").title()
        )
    )

    print(f"✅ Skill scaffolded: {skill_dir}")
    print(f"\nCreated:")
    print(f"  {skill_dir}/SKILL.md        ← edit this")
    print(f"  {skill_dir}/scripts/        ← add Python/Bash automation")
    print(f"  {skill_dir}/references/     ← add docs loaded into context")
    print(f"  {skill_dir}/assets/         ← add templates and boilerplate")
    print(f"\nNext steps:")
    print(f"  1. Edit {skill_dir}/SKILL.md")
    print(f"  2. python scripts/validate_all.py")
    print(f"  3. Add skill to CLAUDE.md and .gemini/GEMINI.md")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scaffold a new agent skill."
    )
    parser.add_argument("name", help="Skill name (lowercase-hyphenated, e.g. my-skill)")
    parser.add_argument(
        "--path",
        default=str(DEFAULT_SKILLS_PATH),
        help=f"Skills directory (default: {DEFAULT_SKILLS_PATH})"
    )
    args = parser.parse_args()

    try:
        name = validate_name(args.name)
    except ValueError as e:
        print(f"❌ {e}")
        sys.exit(1)

    skills_path = Path(args.path)
    if not skills_path.exists():
        print(f"❌ Skills path does not exist: {skills_path}")
        print(f"   Create it first: mkdir -p {skills_path}")
        sys.exit(1)

    scaffold_skill(name, skills_path)


if __name__ == "__main__":
    main()