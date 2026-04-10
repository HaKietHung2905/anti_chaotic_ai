#!/usr/bin/env python3
"""
Validate all skills in .agent/skills/.
Checks: structure, frontmatter fields, naming, token estimate.

Usage: python scripts/validate_all.py
       python scripts/validate_all.py --path .agent/skills
       python scripts/validate_all.py --skill paper-reader
"""
from __future__ import annotations
import os
import re
import sys
import argparse
from pathlib import Path
from dataclasses import dataclass, field

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SKILLS_PATH = ROOT / ".agent" / "skills"

REQUIRED_FRONTMATTER = ["name", "description"]
RECOMMENDED_FRONTMATTER = ["license", "metadata"]
TOKEN_LIMIT = 5000
TOKEN_WARNING = 4000


@dataclass
class ValidationResult:
    skill: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return len(self.errors) == 0


def estimate_tokens(text: str) -> int:
    """Rough token estimate: ~0.75 tokens per word."""
    words = len(text.split())
    return int(words / 0.75)


def parse_frontmatter(content: str) -> tuple[dict, str]:
    """Extract YAML frontmatter and body from a markdown string."""
    match = re.match(r"^---\n(.*?)\n---\n?(.*)", content, re.DOTALL)
    if not match:
        return {}, content

    fm_raw = match.group(1)
    body = match.group(2)

    # Simple key extraction (handles basic YAML)
    fm = {}
    for line in fm_raw.splitlines():
        kv = re.match(r"^(\w[\w-]*):\s*(.*)", line)
        if kv:
            fm[kv.group(1)] = kv.group(2).strip()

    return fm, body


def validate_skill(skill_path: Path) -> ValidationResult:
    name = skill_path.name
    result = ValidationResult(skill=name)

    # 1. SKILL.md must exist
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        result.errors.append("Missing SKILL.md")
        return result

    content = skill_md.read_text(encoding="utf-8")

    # 2. Frontmatter must exist
    fm, body = parse_frontmatter(content)
    if not fm:
        result.errors.append("Missing or malformed frontmatter (expected --- ... ---)")
        return result

    # 3. Required fields
    for field_name in REQUIRED_FRONTMATTER:
        if field_name not in fm or not fm[field_name]:
            result.errors.append(f"Missing required frontmatter field: '{field_name}'")

    # 4. Name must match directory
    if "name" in fm and fm["name"] != name:
        result.errors.append(
            f"Frontmatter name '{fm['name']}' does not match directory name '{name}'"
        )

    # 5. Name format
    if "name" in fm:
        if not re.match(r"^[a-z0-9][a-z0-9-]*[a-z0-9]$", fm["name"]):
            result.errors.append(
                f"Skill name '{fm['name']}' must be lowercase-hyphenated (a-z, 0-9, -)"
            )

    # 6. Description should have trigger keywords
    if "description" in fm:
        desc = fm["description"]
        if len(desc) < 20:
            result.warnings.append("Description is very short — add trigger keywords")
        if "trigger" not in desc.lower() and "triggers" not in desc.lower() and "use when" not in desc.lower():
            result.warnings.append("Description should mention when to use this skill (trigger keywords)")

    # 7. Recommended fields
    for field_name in RECOMMENDED_FRONTMATTER:
        if field_name not in fm:
            result.warnings.append(f"Recommended frontmatter field missing: '{field_name}'")

    # 8. Token limit
    tokens = estimate_tokens(content)
    if tokens > TOKEN_LIMIT:
        result.errors.append(
            f"SKILL.md is too large (~{tokens} tokens, limit {TOKEN_LIMIT}). "
            "Move large content to references/ or assets/."
        )
    elif tokens > TOKEN_WARNING:
        result.warnings.append(
            f"SKILL.md is getting large (~{tokens} tokens). "
            f"Consider moving some content to references/."
        )

    # 9. Body should not be empty
    if len(body.strip()) < 50:
        result.warnings.append("SKILL.md body is very short — add instructions")

    # 10. Check for TODO placeholders
    if "TODO" in content:
        todo_count = content.count("TODO")
        result.warnings.append(f"SKILL.md contains {todo_count} TODO(s) — remember to fill them in")

    # 11. Check directory structure
    for sub in ["scripts", "references", "assets"]:
        if not (skill_path / sub).exists():
            result.warnings.append(f"Missing optional directory: {sub}/")

    return result


def validate_all(skills_path: Path, filter_skill: str | None = None) -> bool:
    if not skills_path.exists():
        print(f"❌ Skills path not found: {skills_path}")
        return False

    skills = sorted(
        p for p in skills_path.iterdir()
        if p.is_dir() and not p.name.startswith(".")
    )

    if not skills:
        print(f"⚠️  No skills found in {skills_path}")
        return True

    if filter_skill:
        skills = [s for s in skills if s.name == filter_skill]
        if not skills:
            print(f"❌ Skill '{filter_skill}' not found in {skills_path}")
            return False

    all_passed = True
    results: list[ValidationResult] = []

    for skill_path in skills:
        result = validate_skill(skill_path)
        results.append(result)
        if not result.passed:
            all_passed = False

    # Print results
    print(f"\nValidating {len(results)} skill(s) in {skills_path}\n")
    print("─" * 50)

    for result in results:
        icon = "✅" if result.passed else "❌"
        warn_str = f" ({len(result.warnings)} warning(s))" if result.warnings else ""
        print(f"{icon} {result.skill}{warn_str}")

        for err in result.errors:
            print(f"   ✗ {err}")
        for warn in result.warnings:
            print(f"   ⚠ {warn}")

    print("─" * 50)
    passed = sum(1 for r in results if r.passed)
    print(f"\n{passed}/{len(results)} skills passed validation.\n")

    return all_passed


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate agent skills.")
    parser.add_argument(
        "--path",
        default=str(DEFAULT_SKILLS_PATH),
        help=f"Skills directory (default: {DEFAULT_SKILLS_PATH})"
    )
    parser.add_argument(
        "--skill",
        default=None,
        help="Validate a single skill by name"
    )
    args = parser.parse_args()

    passed = validate_all(Path(args.path), filter_skill=args.skill)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()