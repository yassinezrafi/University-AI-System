---
name: exam-generator
description: "Generate realistic, calibrated university practice exams, mock tests, and targeted drill sets grounded in the student's actual course materials and past exam format. Keeps solutions hidden until the student submits an attempt, then grades with a transparent partial-credit rubric. Use when the student asks for practice problems, a mock exam, or an unassisted test."
disable-model-invocation: false
user-invocable: true
effort: high
chains_well_with:
  - "course-analyzer"
  - "unassisted-evidence-checkpoint"
  - "confidence-calibration-check"
  - "mistake-analyzer"
tags: ["exam", "mock-test", "practice-questions", "rubric", "assessment", "university"]
---

# Exam Generator

## Purpose

Create high-fidelity university practice exams and targeted drill sets tailored to the student's course materials, exam format, and weak spots — enforcing **authentic closed-book testing conditions** before revealing answers, followed by strict, constructive rubric-based grading.

## When to Use

- The student asks for practice questions, a timed mock exam, a topic quiz, or "test me on Chapter 1–5."
- Best used after `course-analyzer` (to match course emphasis) and paired with `unassisted-evidence-checkpoint` (to verify independent exam readiness) and `mistake-analyzer` (to dissect errors afterward).

## Workflow

### Step 1 — Scope & Format Calibration
Check workspace course files (lectures, TDs, past exams) first. Ask only for missing essentials:
- **Topic scope**: Specific chapter(s) or comprehensive final?
- **Format & Length**: Quick 3-question drill (15 min), section quiz (30 min), or full mock exam (60–120+ min)? Question types (MCQ with distractors, short-answer definitions/counterexamples, mathematical proofs, code tracing/writing, multi-part synthesis)?
- **Difficulty mix**: Standard exam balance (default: ~30% core/routine, ~50% multi-step application/proof, ~20% synthesis/edge-case stretch) or targeted weak-area drill?

### Step 2 — Design the Exam Blueprint (Internal Quality Check)
Before outputting questions, ensure the exam tests *understanding*, not rote keyword matching:
- **Mirror course notation, conventions, and past-exam style** when course materials exist.
- **Prevent answer-leaking**: Do not put hints inside question stems unless the exam itself is scaffolded; vary numbers/scenarios from textbook examples so recall alone isn't enough.
- **Include classic university exam archetypes**:
  - *"True/False with justification or counterexample"* (exposes surface familiarity)
  - *"Prove or derive X under assumptions Y"*
  - *"Trace / find the bug / analyze complexity of snippet Z"*
  - *"Multi-part problem"* (Part A checks setup, Part B builds on A, Part C tests an edge case or extension)
- **Verify solvability**: Mentally solve every generated question and check that all parameters, bounds, and edge cases are well-defined and unambiguous.

### Step 3 — Deliver the Exam (Solutions Withheld by Default)
Present the exam cleanly with:
- Total points, suggested time per section, and allowed aids (e.g., "closed-book, no notes").
- Clear numbering and point weights per sub-question (e.g., `[10 pts]`).
- **Do NOT include solutions or answer keys in the initial message** (unless the student explicitly requests a printable exam + separate answer file).
- Prompt the student (optionally with `confidence-calibration-check`): *"Reply with your answers (and optionally your confidence 0–100% on each question) when you're ready for grading."*

If the student asks to save the mock exam (and/or a separate `solutions.md`) to the workspace, write two separate files so they don't accidentally spoil themselves while working.

### Step 4 — Grade Against a Point Rubric
Once the student submits their attempt:
1. **Score item-by-item** using a clear partial-credit rubric (e.g., Setup/Method, Execution/Proof Steps, Edge Cases/Conclusion).
2. **Distinguish near-misses from core gaps**: Credit valid alternative methods or correct reasoning before an arithmetic slip.
3. **Give concise model solutions** only for questions answered (or after confirming they're ready to stop attempting skipped ones).
4. **Produce a Diagnostic Summary**:
   - Total Score & Section Breakdown
   - Confidence Calibration note (if confidence ratings were given)
   - Top 2–3 recurring error patterns -> offer to run `mistake-analyzer` on the missed questions!

## Guardrails

- **Never fabricate course facts**: Only test topics actually in the specified syllabus/files or standard to the named subject scope.
- **Never leak answers early**: Treat the exam attempt as an `unassisted-evidence-checkpoint` unless the student asks to switch to coached mode.
- **Double-check math/code/logic** in every generated question so there are no impossible conditions or wrong answer keys.

## Workspace Integration

- Ground mock exams in `cours/<subject>/` materials (using `scripts/extract_material.py` for PDF/PPTX/DOCX), save the paper in `Study-Output/Mock-Exams/<exam-id>.md` (from `Templates/Exam-Paper-Template.md`) and keep `<exam-id>-ANSWER-KEY.md` separate and hidden until the student submits an attempt.
- After grading an attempt, save the graded breakdown to `Study-Output/Corrections/`, append to `Progress/Study-History.md`, update `Progress/Weak-Topics.md`, and sync `Progress/Dashboard.json` (never fabricate scores).
