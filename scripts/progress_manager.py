"""Update real course chapter progress, study sessions, and exam calendar safely."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from datetime import datetime, timezone
from typing import Any

from exam_engine import append_study_history, load_json, save_json
from scan_courses import write_course_index, collect_course_files


def workspace_root() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parent.parent


def set_chapter_status(root: pathlib.Path, course_id: str, chapter_id: str, status: str) -> dict[str, Any]:
    if status not in {"Not Started", "In Progress", "Completed"}:
        raise ValueError(f"Invalid status: {status}")
    dash_path = root / "Progress" / "Dashboard.json"
    dash = load_json(dash_path)
    target_course = None
    for c in dash.get("courses", []):
        if c["id"] == course_id or c["folder"] == course_id:
            target_course = c
            for ch in c.get("chapters", []):
                if ch["id"] == chapter_id or ch["file_name"] == chapter_id:
                    ch["status"] = status
            completed = sum(1 for ch in c["chapters"] if ch["status"] == "Completed")
            c["completed_chapters"] = completed
            c["progress_pct"] = round((completed / c["total_chapters"]) * 100) if c["total_chapters"] else 0
            cdir = root / "cours" / c["folder"]
            if cdir.is_dir():
                write_course_index(cdir, c, collect_course_files(cdir))
            break
    if target_course is None:
        raise KeyError(f"Course not found: {course_id}")
    dash["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    save_json(dash_path, dash)
    return target_course


def add_exam_event(root: pathlib.Path, date_str: str, course: str, exam_type: str, scope: str, duration: str) -> None:
    dash_path = root / "Progress" / "Dashboard.json"
    dash = load_json(dash_path)
    dash.setdefault("upcoming_exams", []).append({
        "date": date_str,
        "course": course,
        "type": exam_type,
        "scope": scope,
        "duration": duration,
        "status": "Planned",
    })
    dash["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    save_json(dash_path, dash)

    cal_path = root / "Progress" / "Exam-Calendar.md"
    lines = [ln for ln in cal_path.read_text(encoding="utf-8").splitlines() if "*No exams scheduled yet*" not in ln]
    lines.append(f"| {date_str} | {course} | {exam_type} | {scope} | {duration} | Planned |")
    cal_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def log_session(root: pathlib.Path, course: str, mode: str, topic: str, outcome: str) -> None:
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    dash_path = root / "Progress" / "Dashboard.json"
    dash = load_json(dash_path)
    dash.setdefault("study_sessions", []).append({
        "date": date_str,
        "course": course,
        "mode": mode,
        "topic": topic,
        "outcome": outcome,
    })
    dash["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    save_json(dash_path, dash)
    append_study_history(root, date_str, course, mode, topic, outcome)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Manage real University-AI study progress.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ch = sub.add_parser("chapter", help="Update a chapter status")
    p_ch.add_argument("--course", required=True)
    p_ch.add_argument("--chapter", required=True)
    p_ch.add_argument("--status", required=True, choices=["Not Started", "In Progress", "Completed"])

    p_ex = sub.add_parser("exam", help="Add an upcoming exam")
    p_ex.add_argument("--date", required=True)
    p_ex.add_argument("--course", required=True)
    p_ex.add_argument("--type", required=True)
    p_ex.add_argument("--scope", required=True)
    p_ex.add_argument("--duration", required=True)

    p_ses = sub.add_parser("session", help="Log a real study session")
    p_ses.add_argument("--course", required=True)
    p_ses.add_argument("--mode", required=True)
    p_ses.add_argument("--topic", required=True)
    p_ses.add_argument("--outcome", required=True)

    args = parser.parse_args()
    root = workspace_root()
    if args.cmd == "chapter":
        res = set_chapter_status(root, args.course, args.chapter, args.status)
        print(json.dumps({"course": res["title"], "progress_pct": res["progress_pct"]}, indent=2))
    elif args.cmd == "exam":
        add_exam_event(root, args.date, args.course, args.type, args.scope, args.duration)
        print("Added upcoming exam.")
    elif args.cmd == "session":
        log_session(root, args.course, args.mode, args.topic, args.outcome)
        print("Logged study session.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
