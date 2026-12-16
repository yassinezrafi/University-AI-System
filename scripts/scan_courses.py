"""Scan cours/ directory and generate real course INDEX.md files and Progress/Dashboard.json."""

from __future__ import annotations

import json
import pathlib
import re
import sys
from datetime import datetime, timezone
from typing import Any

IGNORE_DIRS = {".metadata", ".settings", "bin", "target", "build", "node_modules", "__pycache__", ".git"}
IGNORE_FILES = {"desktop.ini", ".DS_Store", ".classpath", ".project", "INDEX.md", "course-meta.json"}
IGNORE_EXTS = {".class", ".lnk"}
STUDY_EXTS = {".pdf", ".pptx", ".ppt", ".docx", ".doc", ".md", ".txt", ".sql", ".java", ".c", ".cpp", ".py", ".html", ".css", ".js", ".pkt"}

SUBJECT_CATEGORY_MAP = {
    "conception des systèmes d'information": ("Software Modeling & UML", "deep-tutor"),
    "atelier framework de développement": ("Web Frameworks (HTML/CSS/JS/Bootstrap)", "programming-tutor"),
    "génie logiciel": ("Software Engineering", "deep-tutor"),
    "gestion d'entreprise": ("Management & Entrepreneurship", "deep-tutor"),
    "graphes et optimisation": ("Graphs & Optimization", "algorithm-tutor"),
    "ingéniérie des bases de données": ("Databases & PL/SQL", "programming-tutor"),
    "ingénierie des bases de données": ("Databases & PL/SQL", "programming-tutor"),
    "programmation java": ("Object-Oriented Programming (Java)", "programming-tutor"),
    "services des réseaux": ("Computer Networks", "deep-tutor"),
    "probabilité et statistique": ("Statistics & Probability", "math-tutor"),
    "théorie des langages des automates": ("Automata & Formal Languages", "math-tutor"),
    "anglais 3": ("English for Computing", "deep-tutor"),
}


def slugify(name: str) -> str:
    """Create a clean ASCII-friendly slug for IDs and deck names."""
    replacements = {"é": "e", "è": "e", "ê": "e", "à": "a", "ù": "u", "ç": "c", "ô": "o", "î": "i", "&": "and"}
    s = name.lower()
    for k, v in replacements.items():
        s = s.replace(k, v)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "course"


def classify_file(rel_path: str) -> str:
    """Classify a course file into lecture, lab/td, photo/notes, or code/resource."""
    low = rel_path.lower()
    ext = pathlib.Path(rel_path).suffix.lower()
    if ext in {".jpg", ".jpeg", ".png", ".webp"}:
        return "photos_notes"
    if any(tok in low for tok in ("td", "tp", "compte_rendu", "corrig", "wireframing", "scrum")):
        return "exercises_labs"
    if ext in {".pdf", ".pptx", ".ppt", ".docx"}:
        return "lectures_docs"
    return "code_assets"


def collect_course_files(course_dir: pathlib.Path) -> list[dict[str, str]]:
    """Collect real non-artifact files inside a course folder."""
    files: list[dict[str, str]] = []
    for p in sorted(course_dir.rglob("*")):
        if any(part in IGNORE_DIRS for part in p.parts):
            continue
        if not p.is_file():
            continue
        if p.name in IGNORE_FILES or p.suffix.lower() in IGNORE_EXTS:
            continue
        rel = p.relative_to(course_dir).as_posix()
        files.append({
            "name": p.name,
            "path": f"cours/{course_dir.name}/{rel}",
            "relative_path": rel,
            "ext": p.suffix.lower(),
            "kind": classify_file(rel),
        })
    return files


def count_pages_if_fast(path: pathlib.Path) -> int | None:
    """Return page/slide count for PDF or PPTX if small/fast, else None."""
    ext = path.suffix.lower()
    try:
        if ext == ".pdf":
            import pymupdf
            with pymupdf.open(str(path)) as doc:
                return len(doc)
        if ext == ".pptx":
            from pptx import Presentation
            return len(Presentation(str(path)).slides)
    except Exception:
        return None
    return None


def load_existing_dashboard(path: pathlib.Path) -> dict[str, Any]:
    """Load existing Progress/Dashboard.json if present so real user progress is preserved."""
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "schema_version": "1.0",
        "generated_at": "",
        "courses": [],
        "weak_topics": [],
        "upcoming_exams": [],
        "study_sessions": [],
        "quiz_results": [],
        "study_timer_stats": {
            "total_study_seconds": 0,
            "total_rest_seconds": 0,
            "daily_goal_minutes": 120,
        },
    }


def write_course_index(course_dir: pathlib.Path, course_record: dict[str, Any], files: list[dict[str, str]]) -> None:
    """Write cours/<course>/INDEX.md with real file links and chapter progress."""
    lectures = [f for f in files if f["kind"] == "lectures_docs"]
    labs = [f for f in files if f["kind"] == "exercises_labs"]
    photos = [f for f in files if f["kind"] == "photos_notes"]
    code = [f for f in files if f["kind"] == "code_assets"]

    lines = [
        f"# {course_record['title']} — Course Index",
        "",
        f"- **Course ID**: `{course_record['id']}`",
        f"- **Category**: {course_record['category']}",
        f"- **Recommended Primary Tutor**: `{course_record['recommended_skill']}`",
        f"- **Anki Deck**: `University::{course_record['anki_deck_suffix']}`",
        f"- **Overall Progress**: `{course_record['progress_pct']}%` ({course_record['completed_chapters']}/{course_record['total_chapters']} chapters completed)",
        "",
        "## Quick Links",
        "- [Course Summaries](../../Study-Output/Summaries/)",
        "- [Exercises](../../Study-Output/Exercises/)",
        "- [Corrections](../../Study-Output/Corrections/)",
        "- [Mock Exams](../../Study-Output/Mock-Exams/)",
        "- [Weak Topics](../../Progress/Weak-Topics.md)",
        "",
        "## Chapters & Lecture Materials",
        "",
        "| # | Chapter / Material | Format | Pages/Slides | Status | File |",
        "|---|---|---|---|---|---|",
    ]
    for idx, ch in enumerate(course_record["chapters"], start=1):
        units = str(ch["units"]) if ch["units"] is not None else "—"
        rel = ch["relative_path"]
        lines.append(f"| {idx} | {ch['title']} | `{ch['ext'] or 'file'}` | {units} | `{ch['status']}` | [{ch['file_name']}]({rel}) |")

    if not course_record["chapters"]:
        lines.append("| — | *No PDF/PPTX/DOCX lecture files found yet* | — | — | — | — |")

    lines.extend(["", "## TDs, TPs & Practice Files"])
    if labs:
        for f in labs:
            lines.append(f"- [{f['relative_path']}]({f['relative_path']})")
    else:
        lines.append("- *No TD/TP files detected yet.*")

    if photos:
        lines.extend(["", f"## Photos & Handwritten Notes ({len(photos)} files)"])
        for f in photos:
            lines.append(f"- [{f['relative_path']}]({f['relative_path']})")

    if code:
        lines.extend(["", f"## Code, Projects & Additional Assets ({len(code)} files)"])
        for f in code[:25]:
            lines.append(f"- [{f['relative_path']}]({f['relative_path']})")
        if len(code) > 25:
            lines.append(f"- *...and {len(code) - 25} more files in this folder.*")

    (course_dir / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def scan_workspace(root: pathlib.Path) -> dict[str, Any]:
    """Scan cours/ and update all course INDEX.md files and Progress/Dashboard.json."""
    cours_dir = root / "cours"
    progress_dir = root / "Progress"
    progress_dir.mkdir(parents=True, exist_ok=True)
    dash_path = progress_dir / "Dashboard.json"

    existing = load_existing_dashboard(dash_path)
    prev_courses = {c["id"]: c for c in existing.get("courses", []) if isinstance(c, dict) and "id" in c}

    courses_out: list[dict[str, Any]] = []
    for cdir in sorted((d for d in cours_dir.iterdir() if d.is_dir()), key=lambda d: d.name.lower()):
        cid = slugify(cdir.name)
        cat, skill = SUBJECT_CATEGORY_MAP.get(cdir.name.lower(), ("University Course", "deep-tutor"))
        files = collect_course_files(cdir)
        prev = prev_courses.get(cid, {})
        prev_chapters = {ch["path"]: ch for ch in prev.get("chapters", []) if isinstance(ch, dict) and "path" in ch}

        chapters: list[dict[str, Any]] = []
        for f in files:
            if f["kind"] == "lectures_docs":
                old = prev_chapters.get(f["path"], {})
                units = old.get("units")
                if units is None and f["ext"] in {".pdf", ".pptx"}:
                    units = count_pages_if_fast(root / f["path"])
                chapters.append({
                    "id": slugify(pathlib.Path(f["name"]).stem),
                    "title": pathlib.Path(f["name"]).stem,
                    "file_name": f["name"],
                    "path": f["path"],
                    "relative_path": f["relative_path"],
                    "ext": f["ext"],
                    "units": units,
                    "status": old.get("status", "Not Started"),
                    "study_seconds": int(old.get("study_seconds", 0) or 0),
                })

        completed = sum(1 for ch in chapters if ch["status"] == "Completed")
        total_ch = len(chapters)
        pct = round((completed / total_ch) * 100) if total_ch > 0 else 0
        general_secs = int(prev.get("general_study_seconds", 0) or 0)
        course_study_secs = general_secs + sum(ch["study_seconds"] for ch in chapters)

        deck_suffix = "".join(w.capitalize() for w in cid.split("-"))
        record = {
            "id": cid,
            "folder": cdir.name,
            "title": cdir.name,
            "category": cat,
            "recommended_skill": skill,
            "anki_deck_suffix": deck_suffix,
            "index_path": f"cours/{cdir.name}/INDEX.md",
            "total_files": len(files),
            "total_chapters": total_ch,
            "completed_chapters": completed,
            "progress_pct": pct,
            "general_study_seconds": general_secs,
            "study_seconds": course_study_secs,
            "chapters": chapters,
            "lab_files": [f["path"] for f in files if f["kind"] == "exercises_labs"],
        }
        write_course_index(cdir, record, files)
        courses_out.append(record)

    total_study_secs = sum(c["study_seconds"] for c in courses_out)
    prev_timer_stats = existing.get("study_timer_stats", {})
    dashboard = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "courses": courses_out,
        "weak_topics": existing.get("weak_topics", []),
        "upcoming_exams": existing.get("upcoming_exams", []),
        "study_sessions": existing.get("study_sessions", []),
        "quiz_results": existing.get("quiz_results", []),
        "study_timer_stats": {
            "total_study_seconds": max(total_study_secs, int(prev_timer_stats.get("total_study_seconds", 0) or 0)),
            "total_rest_seconds": int(prev_timer_stats.get("total_rest_seconds", 0) or 0),
            "daily_goal_minutes": int(prev_timer_stats.get("daily_goal_minutes", 120) or 120),
        },
    }
    dash_path.write_text(json.dumps(dashboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    seed_path = root / "Dashboard" / "dashboard-data.js"
    seed_path.parent.mkdir(parents=True, exist_ok=True)
    seed_path.write_text(
        "// Auto-generated from Progress/Dashboard.json for zero-backend file:// loading\n"
        f"window.__DASHBOARD_SEED__ = {json.dumps(dashboard, ensure_ascii=False, indent=2)};\n",
        encoding="utf-8",
    )
    return dashboard


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    root = pathlib.Path(__file__).resolve().parent.parent
    dash = scan_workspace(root)
    print(f"Scanned {len(dash['courses'])} courses -> updated INDEX.md files and Progress/Dashboard.json")
    for c in dash["courses"]:
        print(f"  - {c['title']}: {c['total_chapters']} chapters, {len(c['lab_files'])} labs/TDs, {c['total_files']} total files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
