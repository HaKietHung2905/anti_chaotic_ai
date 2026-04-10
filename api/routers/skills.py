"""
/api/skills — list, create, validate
"""
from __future__ import annotations
import re
import shutil
import sys
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[2]
SKILLS_DIR = ROOT / ".agent" / "skills"
sys.path.insert(0, str(ROOT / "scripts"))

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────────────────────

class SkillItem(BaseModel):
    name: str
    description: str
    version: str
    author: str
    trigger: str
    todo_count: int
    valid: bool
    has_scripts: bool
    has_references: bool
    has_assets: bool


class CreateSkillRequest(BaseModel):
    name: str


class ValidationResult(BaseModel):
    skill: str
    passed: bool
    errors: List[str]
    warnings: List[str]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _fm_field(fm: str, k: str) -> str:
    m = re.search(rf"^{k}:\s*(.+)$", fm, re.MULTILINE)
    return m.group(1).strip().strip('"') if m else ""


def _parse_skill(path: Path) -> SkillItem:
    skill_md = path / "SKILL.md"
    name = path.name
    description = trigger = version = author = ""
    todo_count = 0
    valid = False

    if skill_md.exists():
        content = skill_md.read_text(encoding="utf-8")
        todo_count = content.count("TODO")

        fm_m = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
        if fm_m:
            fm = fm_m.group(1)
            description = _fm_field(fm, "description")[:120]
            version = _fm_field(fm, "version")
            author = _fm_field(fm, "author")
            valid = bool(_fm_field(fm, "name") and _fm_field(fm, "description"))

        trig_m = re.search(r"[Tt]riggers?:\s*(.+?)(?:\.|$)", description)
        trigger = trig_m.group(1).strip() if trig_m else ""

    return SkillItem(
        name=name,
        description=description,
        version=version,
        author=author,
        trigger=trigger,
        todo_count=todo_count,
        valid=valid and todo_count == 0,
        has_scripts=(path / "scripts").exists(),
        has_references=(path / "references").exists(),
        has_assets=(path / "assets").exists(),
    )


def _validate_skill(path: Path) -> ValidationResult:
    name = path.name
    errors: List[str] = []
    warnings: List[str] = []

    skill_md = path / "SKILL.md"
    if not skill_md.exists():
        return ValidationResult(skill=name, passed=False, errors=["Missing SKILL.md"], warnings=[])

    content = skill_md.read_text(encoding="utf-8")
    fm_m = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)

    if not fm_m:
        errors.append("Missing or malformed frontmatter")
        return ValidationResult(skill=name, passed=False, errors=errors, warnings=warnings)

    fm = fm_m.group(1)
    n = _fm_field(fm, "name")

    if not n:
        errors.append("Missing required field: 'name'")
    elif n != name:
        errors.append(f"name '{n}' doesn't match dir '{name}'")

    if not _fm_field(fm, "description"):
        errors.append("Missing required field: 'description'")
    elif len(_fm_field(fm, "description")) < 20:
        warnings.append("Description is very short — add trigger keywords")

    if not _fm_field(fm, "license"):
        warnings.append("Recommended field missing: 'license'")

    tokens = int(len(content.split()) / 0.75)
    if tokens > 5000:
        errors.append(f"SKILL.md too large (~{tokens} tokens, limit 5000)")
    elif tokens > 4000:
        warnings.append(f"SKILL.md getting large (~{tokens} tokens)")

    if content.count("TODO") > 0:
        warnings.append(f"{content.count('TODO')} TODO(s) remaining")

    return ValidationResult(
        skill=name,
        passed=len(errors) == 0,
        errors=errors,
        warnings=warnings,
    )


# ── Routes ────────────────────────────────────────────────────────────────────
# NOTE: /validate/all and /validate/{name} must be defined BEFORE /{name}
# otherwise FastAPI matches "validate" as the {name} path parameter.

@router.get("/validate/all", response_model=List[ValidationResult])
async def validate_all():
    """Validate all skills."""
    dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and not p.name.startswith("."))
    return [_validate_skill(d) for d in dirs]


@router.get("/validate/{name}", response_model=ValidationResult)
async def validate_skill(name: str):
    """Validate a single skill."""
    path = SKILLS_DIR / name
    if not path.exists():
        raise HTTPException(status_code=404, detail="Skill not found")
    return _validate_skill(path)


@router.get("/", response_model=List[SkillItem])
async def list_skills():
    """List all skills in .agent/skills/."""
    SKILLS_DIR.mkdir(parents=True, exist_ok=True)
    dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and not p.name.startswith("."))
    return [_parse_skill(d) for d in dirs]


@router.get("/{name}/content")
async def get_skill_content(name: str):
    """Get raw SKILL.md content."""
    path = SKILLS_DIR / name / "SKILL.md"
    if not path.exists():
        raise HTTPException(status_code=404, detail="SKILL.md not found")
    return {"name": name, "content": path.read_text(encoding="utf-8")}


@router.get("/{name}", response_model=SkillItem)
async def get_skill(name: str):
    path = SKILLS_DIR / name
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Skill not found: {name}")
    return _parse_skill(path)


@router.post("/", response_model=SkillItem)
async def create_skill(req: CreateSkillRequest):
    """Scaffold a new skill directory."""
    name = req.name.lower().strip()

    if not re.match(r"^[a-z0-9][a-z0-9-]*[a-z0-9]$", name):
        raise HTTPException(status_code=400, detail=f"Invalid skill name '{name}'")

    path = SKILLS_DIR / name
    if path.exists():
        raise HTTPException(status_code=409, detail=f"Skill '{name}' already exists")

    for sub in ["scripts", "references", "assets"]:
        (path / sub).mkdir(parents=True, exist_ok=True)

    title = name.replace("-", " ").title()
    (path / "SKILL.md").write_text(
        f"---\nname: {name}\n"
        f"description: TODO - describe when to use this skill and trigger keywords.\n"
        f"license: MIT\nmetadata:\n  author: your-github-username\n  version: \"1.0\"\n---\n\n"
        f"# {title} Standards\n\n## Overview\n\nTODO\n\n## Workflow\n\n1. TODO\n\n## Standards\n\n- TODO\n",
        encoding="utf-8",
    )
    return _parse_skill(path)


@router.delete("/{name}")
async def delete_skill(name: str):
    """Delete a skill directory."""
    path = SKILLS_DIR / name
    if not path.exists():
        raise HTTPException(status_code=404, detail="Skill not found")
    shutil.rmtree(path)
    return {"deleted": name}