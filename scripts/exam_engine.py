"""Exam Engine for University-AI: creates separated mock exams & answer keys, gates key reveal, grades attempts, and updates Weak-Topics.md."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from datetime import datetime, timezone
from typing import Any


def workspace_root() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parent.parent


def load_json(path: pathlib.Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: pathlib.Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if path.name == "Dashboard.json" and path.parent.name == "Progress":
        seed_path = path.parent.parent / "Dashboard" / "dashboard-data.js"
        seed_path.parent.mkdir(parents=True, exist_ok=True)
        seed_path.write_text(
            "// Auto-generated from Progress/Dashboard.json for zero-backend file:// loading\n"
            f"window.__DASHBOARD_SEED__ = {json.dumps(data, ensure_ascii=False, indent=2)};\n",
            encoding="utf-8",
        )


def list_course_sources(root: pathlib.Path, course_folder: str) -> list[str]:
    """Return real source file paths for a course from Progress/Dashboard.json or cours/."""
    dash_path = root / "Progress" / "Dashboard.json"
    if dash_path.is_file():
        dash = load_json(dash_path)
        for c in dash.get("courses", []):
            if c.get("folder") == course_folder or c.get("id") == course_folder:
                return [ch["path"] for ch in c.get("chapters", [])] + c.get("lab_files", [])
    return []


def create_exam_files(
    root: pathlib.Path,
    exam_id: str,
    course: str,
    scope: str,
    duration_minutes: int,
    total_marks: float,
    difficulty: str,
    instructions: str,
    questions: list[dict[str, Any]],
) -> dict[str, pathlib.Path]:
    """Create separate exam paper, hidden answer key, and metadata file."""
    exam_dir = root / "Study-Output" / "Mock-Exams"
    exam_dir.mkdir(parents=True, exist_ok=True)

    paper_path = exam_dir / f"{exam_id}.md"
    key_path = exam_dir / f"{exam_id}-ANSWER-KEY.md"
    meta_path = exam_dir / f"{exam_id}.meta.json"

    if paper_path.exists() or meta_path.exists():
        raise FileExistsError(f"Exam {exam_id} already exists in {exam_dir}")

    sources = list_course_sources(root, course)
    sources_line = ", ".join(f"`{s}`" for s in sources[:8]) if sources else "`(specify course files)`"

    paper_lines = [
        f"# Mock Exam — {course}",
        "",
        f"- **Exam ID**: `{exam_id}`",
        f"- **Course**: `{course}`",
        f"- **Scope**: {scope}",
        f"- **Grounded Sources**: {sources_line}",
        f"- **Difficulty**: `{difficulty}`",
        f"- **Duration**: `{duration_minutes} minutes`",
        f"- **Total Marks**: `{total_marks}`",
        "",
        "## Instructions",
        instructions.strip(),
        "",
        "> **Do NOT open the separate answer key until you submit your attempt.**",
        "",
        "---",
        "",
    ]

    key_lines = [
        f"# Answer Key & Rubric — {exam_id}",
        "",
        "> **LOCKED UNTIL ATTEMPT SUBMISSION — DO NOT VIEW BEFORE SUBMITTING.**",
        "",
        f"- **Exam ID**: `{exam_id}`",
        f"- **Course**: `{course}`",
        f"- **Total Marks**: `{total_marks}`",
        "",
        "---",
        "",
    ]

    for idx, q in enumerate(questions, start=1):
        marks = q.get("marks", 0)
        prompt = q.get("prompt", "").strip()
        topic = q.get("topic", "General")
        citation = q.get("citation", "")
        paper_lines.extend([
            f"### Question {idx} `[{marks} marks]` — *{topic}*",
            "",
            prompt,
            "",
        ])
        key_lines.extend([
            f"### Question {idx} `[{marks} marks]` — *{topic}*",
            f"- **Source Citation**: {citation or 'Course material'}",
            f"- **Model Solution**:\n\n{q.get('solution', '').strip()}",
            "",
            f"- **Rubric**: {q.get('rubric', 'Setup + execution + boundary/edge check')}",
            f"- **Common Trap**: {q.get('trap', 'Verify theorem preconditions and edge cases.')}",
            "",
        ])

    paper_path.write_text("\n".join(paper_lines), encoding="utf-8")
    key_path.write_text("\n".join(key_lines), encoding="utf-8")
    save_json(meta_path, {
        "exam_id": exam_id,
        "course": course,
        "scope": scope,
        "difficulty": difficulty,
        "duration_minutes": duration_minutes,
        "total_marks": total_marks,
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "submitted_at": None,
        "score": None,
        "paper_path": f"Study-Output/Mock-Exams/{exam_id}.md",
        "answer_key_path": f"Study-Output/Mock-Exams/{exam_id}-ANSWER-KEY.md",
        "question_count": len(questions),
    })
    return {"paper": paper_path, "key": key_path, "meta": meta_path}


def append_weak_topics(root: pathlib.Path, course: str, weak_items: list[dict[str, str]], date_str: str) -> None:
    """Append real weak topics to Progress/Weak-Topics.md."""
    if not weak_items:
        return
    wt_path = root / "Progress" / "Weak-Topics.md"
    if not wt_path.is_file():
        wt_path.write_text(
            "# Weak Topics & Trap Log\n\n## Active Weak Topics\n\n"
            "| Date | Course | Topic | Root Cause Category | Prevention Rule / 10-Sec Check | Status |\n"
            "|---|---|---|---|---|---|\n",
            encoding="utf-8",
        )
    content = wt_path.read_text(encoding="utf-8")
    lines = content.splitlines()
    filtered = [ln for ln in lines if "*No weak topics logged yet" not in ln]
    new_rows = []
    for item in weak_items:
        topic = item.get("topic", "Unspecified").replace("|", "/")
        cat = item.get("category", "Conceptual Gap").replace("|", "/")
        rule = item.get("prevention_rule", "Review preconditions & re-drill").replace("|", "/")
        new_rows.append(f"| {date_str} | {course} | {topic} | {cat} | {rule} | Active |")

    insert_at = len(filtered)
    for i, ln in enumerate(filtered):
        if ln.strip().startswith("## Resolved Traps"):
            insert_at = i
            break
    updated = filtered[:insert_at] + new_rows + [""] + filtered[insert_at:]
    wt_path.write_text("\n".join(updated).rstrip() + "\n", encoding="utf-8")


def append_study_history(root: pathlib.Path, date_str: str, course: str, mode: str, topic: str, outcome: str) -> None:
    """Append a real session/exam row to Progress/Study-History.md."""
    hist_path = root / "Progress" / "Study-History.md"
    if not hist_path.is_file():
        hist_path.write_text(
            "# Study History\n\n| Date | Course | Mode / Skill Used | Topic / Material | Outcome / Next Step |\n|---|---|---|---|---|\n",
            encoding="utf-8",
        )
    lines = [ln for ln in hist_path.read_text(encoding="utf-8").splitlines() if "*No study sessions recorded yet*" not in ln]
    lines.append(f"| {date_str} | {course} | {mode} | {topic} | {outcome} |")
    hist_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def grade_exam(
    root: pathlib.Path,
    exam_id: str,
    score: float,
    max_score: float,
    weak_items: list[dict[str, str]],
    notes: str = "",
) -> dict[str, Any]:
    """Record real graded exam results, unlock answer key, and update Progress/."""
    if max_score <= 0 or score < 0 or score > max_score:
        raise ValueError(f"Invalid score {score}/{max_score}")

    exam_dir = root / "Study-Output" / "Mock-Exams"
    meta_path = exam_dir / f"{exam_id}.meta.json"
    if not meta_path.is_file():
        raise FileNotFoundError(f"Exam metadata not found: {meta_path}")

    meta = load_json(meta_path)
    now = datetime.now(timezone.utc)
    date_str = now.strftime("%Y-%m-%d")
    pct = round((score / max_score) * 100, 1)

    meta["status"] = "graded"
    meta["submitted_at"] = now.isoformat(timespec="seconds")
    meta["score"] = score
    meta["max_score"] = max_score
    meta["percentage"] = pct
    meta["grading_notes"] = notes
    save_json(meta_path, meta)

    dash_path = root / "Progress" / "Dashboard.json"
    dash = load_json(dash_path)
    dash.setdefault("quiz_results", []).append({
        "exam_id": exam_id,
        "course": meta["course"],
        "date": date_str,
        "score": score,
        "max_score": max_score,
        "percentage": pct,
        "difficulty": meta.get("difficulty", "Standard"),
        "paper_path": meta.get("paper_path"),
    })
    for wt in weak_items:
        dash.setdefault("weak_topics", []).append({
            "date": date_str,
            "course": meta["course"],
            "topic": wt.get("topic", "Unspecified"),
            "category": wt.get("category", "Conceptual Gap"),
            "prevention_rule": wt.get("prevention_rule", ""),
            "status": "Active",
            "source_exam": exam_id,
        })
    dash.setdefault("study_sessions", []).append({
        "date": date_str,
        "course": meta["course"],
        "mode": "exam-generator + mistake-analyzer",
        "topic": f"Mock Exam {exam_id} ({meta.get('scope', '')})",
        "outcome": f"Scored {score}/{max_score} ({pct}%)",
    })
    dash["generated_at"] = now.isoformat(timespec="seconds")
    save_json(dash_path, dash)

    append_weak_topics(root, meta["course"], weak_items, date_str)
    append_study_history(
        root,
        date_str,
        meta["course"],
        "exam-generator",
        f"{exam_id} ({meta.get('scope', '')})",
        f"{score}/{max_score} ({pct}%)",
    )
    return meta


def reveal_answer_key(root: pathlib.Path, exam_id: str, force: bool = False) -> str:
    """Return answer key text only if attempt was submitted/graded (unless --force)."""
    exam_dir = root / "Study-Output" / "Mock-Exams"
    meta_path = exam_dir / f"{exam_id}.meta.json"
    key_path = exam_dir / f"{exam_id}-ANSWER-KEY.md"
    if not meta_path.is_file() or not key_path.is_file():
        raise FileNotFoundError(f"Exam {exam_id} files not found.")
    meta = load_json(meta_path)
    if meta.get("status") == "pending" and not force:
        raise PermissionError(
            f"Answer key for {exam_id} is locked: submit your attempt first (status='pending')."
        )
    return key_path.read_text(encoding="utf-8")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="University-AI Exam Engine")
    parser.add_argument("--root", help="Override workspace root (for testing)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_create = sub.add_parser("create", help="Create a mock exam + separate answer key from JSON spec")
    p_create.add_argument("spec", help="Path to exam spec JSON")

    p_grade = sub.add_parser("grade", help="Record graded exam attempt and update Weak-Topics.md")
    p_grade.add_argument("--exam-id", required=True)
    p_grade.add_argument("--score", type=float, required=True)
    p_grade.add_argument("--max-score", type=float, required=True)
    p_grade.add_argument("--weak-json", default="[]", help="JSON array of {topic, category, prevention_rule}")
    p_grade.add_argument("--notes", default="")

    p_rev = sub.add_parser("reveal", help="Reveal answer key only after submission")
    p_rev.add_argument("exam_id")
    p_rev.add_argument("--force", action="store_true")

    args = parser.parse_args()
    root = pathlib.Path(args.root) if args.root else workspace_root()

    if args.cmd == "create":
        spec = load_json(pathlib.Path(args.spec))
        paths = create_exam_files(
            root=root,
            exam_id=spec["exam_id"],
            course=spec["course"],
            scope=spec.get("scope", "Course materials"),
            duration_minutes=int(spec.get("duration_minutes", 60)),
            total_marks=float(spec.get("total_marks", 20)),
            difficulty=spec.get("difficulty", "Standard"),
            instructions=spec.get("instructions", "Closed-book. Show all steps and justify complexity/preconditions."),
            questions=spec.get("questions", []),
        )
        print(json.dumps({k: str(v) for k, v in paths.items()}, indent=2))
        return 0

    if args.cmd == "grade":
        weak = json.loads(args.weak_json)
        meta = grade_exam(root, args.exam_id, args.score, args.max_score, weak, args.notes)
        print(json.dumps(meta, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "reveal":
        try:
            print(reveal_answer_key(root, args.exam_id, force=args.force))
            return 0
        except PermissionError as exc:
            print(str(exc), file=sys.stderr)
            return 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
