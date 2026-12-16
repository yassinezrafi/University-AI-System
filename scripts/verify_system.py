"""Comprehensive Phase 8 verification suite for University-AI."""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import tempfile
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import anki_sync
import exam_engine
import extract_material


def assert_true(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def test_skills() -> str:
    skills_dir = ROOT / ".agents" / "skills"
    skill_files = sorted(skills_dir.glob("*/SKILL.md"))
    assert_true(len(skill_files) == 20, f"Expected 20 skills, found {len(skill_files)}")
    required_custom = {
        "deep-tutor", "math-tutor", "programming-tutor", "algorithm-tutor",
        "exam-generator", "course-analyzer", "mistake-analyzer",
    }
    found_names = set()
    for p in skill_files:
        txt = p.read_text(encoding="utf-8")
        m = re.match(r"^---\r?\n(.*?)\r?\n---", txt, re.S)
        assert_true(bool(m), f"Missing YAML frontmatter in {p}")
        fm = m.group(1)
        m_name = re.search(r"^name:\s*(.+)$", fm, re.M)
        m_desc = re.search(r"^description:\s*(.+)$", fm, re.M)
        assert_true(bool(m_name and m_name.group(1).strip()), f"Missing name in {p}")
        assert_true(bool(m_desc and m_desc.group(1).strip()), f"Missing description in {p}")
        found_names.add(p.parent.name)
    assert_true(required_custom.issubset(found_names), f"Missing custom skills: {required_custom - found_names}")
    return f"20/20 skills valid ({len(required_custom)} custom + 13 student-learning)"


def test_rules_and_templates() -> str:
    agents_md = ROOT / "AGENTS.md"
    assert_true(agents_md.is_file(), "AGENTS.md missing")
    rules_txt = agents_md.read_text(encoding="utf-8")
    for kw in ("Cloud AI models only", "cite the exact filename", "Check mathematical answers independently", "Preserve original code structure", "Anki safety"):
        assert_true(kw in rules_txt, f"AGENTS.md missing section/keyword: {kw}")

    templates = [
        "Templates/Chapter-Notes-Template.md",
        "Templates/Exercise-Correction-Template.md",
        "Templates/Exam-Paper-Template.md",
        "Templates/Exam-Answer-Key-Template.md",
        "Templates/Flashcards-Template.json",
    ]
    for rel in templates:
        p = ROOT / rel
        assert_true(p.is_file(), f"Missing template: {rel}")
    json.loads((ROOT / "Templates/Flashcards-Template.json").read_text(encoding="utf-8"))
    return f"AGENTS.md + {len(templates)} templates valid"


def test_dashboard_and_paths() -> str:
    dash_path = ROOT / "Progress" / "Dashboard.json"
    assert_true(dash_path.is_file(), "Progress/Dashboard.json missing")
    dash = json.loads(dash_path.read_text(encoding="utf-8"))
    courses = dash.get("courses", [])
    actual_dirs = {d.name for d in (ROOT / "cours").iterdir() if d.is_dir()}
    indexed_dirs = {c.get("folder") for c in courses}
    assert_true(actual_dirs == indexed_dirs, f"Course mismatch: actual={actual_dirs} vs indexed={indexed_dirs}")
    assert_true("study_timer_stats" in dash, "Missing study_timer_stats in Dashboard.json")

    for c in courses:
        assert_true("study_seconds" in c, f"Missing study_seconds on course {c.get('id')}")
        idx_path = ROOT / c["index_path"]
        assert_true(idx_path.is_file(), f"Missing course INDEX.md: {idx_path}")
        for ch in c.get("chapters", []):
            assert_true("study_seconds" in ch, f"Missing study_seconds on chapter {ch.get('id')}")
            ch_path = ROOT / ch["path"]
            assert_true(ch_path.is_file(), f"Broken chapter path: {ch_path}")

    for req_file in [
        "Progress/Weak-Topics.md",
        "Progress/Exam-Calendar.md",
        "Progress/Study-History.md",
        "Dashboard/index.html",
        "Dashboard/style.css",
        "Dashboard/app.js",
        "Dashboard/dashboard-data.js",
    ]:
        assert_true((ROOT / req_file).is_file(), f"Missing file: {req_file}")

    html_txt = (ROOT / "Dashboard" / "index.html").read_text(encoding="utf-8")
    for elem_id in ("timerStudio", "timerClockDisplay", "timerCourse", "timerChapter", "studyMinutes", "restMinutes", "liveChapterTime", "liveCourseTime", "liveTotalTime", "dailyGoalInput", "timeBreakdownList"):
        assert_true(f'id="{elem_id}"' in html_txt, f"Missing timer element id={elem_id} in Dashboard/index.html")

    node_chk = subprocess.run(["node", "--check", str(ROOT / "Dashboard" / "app.js")], capture_output=True, text=True)
    assert_true(node_chk.returncode == 0, f"Dashboard/app.js syntax error: {node_chk.stderr}")
    return f"{len(courses)} courses synced 1:1 with cours/, timer schema & Dashboard/app.js syntax OK"


def test_extractors() -> str:
    pdf_path = ROOT / "cours" / "Graphes et optimisation" / "cours" / "part1.pdf"
    pptx_path = ROOT / "cours" / "Ingénierie des bases de données" / "cours" / "chapitre_les_curseurs.pptx"
    docx_path = ROOT / "cours" / "Ingénierie des bases de données" / "cours" / "corrigé_rev26.docx"

    pdf_res = extract_material.extract_file(pdf_path, [1])
    assert_true(pdf_res["total_pages"] > 0 and len(pdf_res["items"]) == 1, "PDF extraction failed")
    assert_true("p. 1" in pdf_res["items"][0]["citation"], "PDF citation missing page number")

    pptx_res = extract_material.extract_file(pptx_path, [1])
    assert_true(pptx_res["total_slides"] > 0 and len(pptx_res["items"]) == 1, "PPTX extraction failed")
    assert_true("slide 1" in pptx_res["items"][0]["citation"], "PPTX citation missing slide number")

    docx_res = extract_material.extract_file(docx_path)
    assert_true(len(docx_res["items"][0]["text"]) > 20, "DOCX extraction empty")
    return f"PDF ({pdf_res['total_pages']}p), PPTX ({pptx_res['total_slides']}s), DOCX extracted with citations"


def test_math_sympy() -> str:
    import sympy as sp

    x = sp.Symbol("x")
    integral = sp.integrate(x**2 * sp.exp(x), x)
    deriv = sp.diff(integral, x)
    assert_true(sp.simplify(deriv - x**2 * sp.exp(x)) == 0, "SymPy integration/differentiation check failed")
    M = sp.Matrix([[2, 1], [5, 3]])
    assert_true(M.det() == 1, "SymPy determinant check failed")
    return "SymPy symbolic calculus & linear algebra verification OK"


def test_exam_engine_roundtrip() -> str:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_root = pathlib.Path(tmp)
        (tmp_root / "Progress").mkdir()
        (tmp_root / "Progress" / "Dashboard.json").write_text(
            json.dumps({"schema_version": "1.0", "courses": [], "weak_topics": [], "upcoming_exams": [], "study_sessions": [], "quiz_results": []}),
            encoding="utf-8",
        )
        exam_engine.create_exam_files(
            root=tmp_root,
            exam_id="TEST-01",
            course="Graphes et algorithmes",
            scope="BFS & Dijkstra",
            duration_minutes=45,
            total_marks=20,
            difficulty="Standard",
            instructions="Closed book",
            questions=[{"topic": "Dijkstra", "marks": 20, "prompt": "Why does Dijkstra fail on negative edges?", "solution": "Greedy choice breaks.", "citation": "[part1.pdf, p. 1]"}],
        )
        blocked = False
        try:
            exam_engine.reveal_answer_key(tmp_root, "TEST-01")
        except PermissionError:
            blocked = True
        assert_true(blocked, "Answer key was NOT locked before submission!")

        exam_engine.grade_exam(
            root=tmp_root,
            exam_id="TEST-01",
            score=14,
            max_score=20,
            weak_items=[{"topic": "Dijkstra preconditions", "category": "Conceptual Gap", "prevention_rule": "Check weight >= 0"}],
        )
        key_txt = exam_engine.reveal_answer_key(tmp_root, "TEST-01")
        assert_true("Greedy choice breaks." in key_txt, "Answer key did not unlock after grading")
        wt_txt = (tmp_root / "Progress" / "Weak-Topics.md").read_text(encoding="utf-8")
        assert_true("Dijkstra preconditions" in wt_txt, "Weak-Topics.md not updated")
    return "Exam creation, key lock, grading, unlock, and Weak-Topics.md update OK"


def test_anki_and_mcp() -> str:
    mcp_path = pathlib.Path(r"C:\Users\yassi\.gemini\config\mcp_config.json")
    assert_true(mcp_path.is_file(), "Global mcp_config.json missing")
    cfg = json.loads(mcp_path.read_text(encoding="utf-8"))
    assert_true(list(cfg.keys()) == ["mcpServers"], f"Unexpected top-level keys in mcp_config.json: {list(cfg.keys())}")
    servers = cfg["mcpServers"]
    for srv in ("github-mcp-server", "filesystem", "anki"):
        assert_true(srv in servers, f"Missing '{srv}' inside mcpServers")

    ver = anki_sync.invoke("version")
    decks = anki_sync.invoke("deckNames")
    assert_true(ver == 6 and isinstance(decks, list), "AnkiConnect check failed")

    with tempfile.TemporaryDirectory() as tmp:
        fc_path = pathlib.Path(tmp) / "cards.json"
        fc_path.write_text(json.dumps({
            "deck": "University::Test",
            "cards": [
                {"front": "What is BFS time complexity?", "back": "O(V + E)"},
                {"front": "  what is bfs time complexity? ", "back": "Duplicate should be caught"},
            ],
        }), encoding="utf-8")
        plan = anki_sync.preview_sync(fc_path)
        assert_true(len(plan["to_add"]) == 1 and len(plan["duplicates"]) == 1, "Anki duplicate check failed")

    return f"mcp_config.json schema OK ({list(servers.keys())}); AnkiConnect v{ver} live ({len(decks)} deck(s)); duplicate check OK"


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    tests = [
        ("Skills", test_skills),
        ("Rules & Templates", test_rules_and_templates),
        ("Dashboard & Paths", test_dashboard_and_paths),
        ("PDF/PPTX/DOCX Extractors", test_extractors),
        ("SymPy Verification", test_math_sympy),
        ("Exam Engine Round-Trip", test_exam_engine_roundtrip),
        ("Anki & MCP Config", test_anki_and_mcp),
    ]
    failed = 0
    for name, fn in tests:
        try:
            detail = fn()
            print(f"[PASS] {name}: {detail}")
        except Exception as exc:
            failed += 1
            print(f"[FAIL] {name}: {exc}")
    print(f"\nSummary: {len(tests) - failed}/{len(tests)} checks passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
