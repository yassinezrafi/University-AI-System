---
name: course-analyzer
description: "Analyze university course materials (syllabi, lecture notes, slides, problem sets, and past exams) to build a prioritized Exam Revision Blueprint, concept dependency map, and high-yield study plan. Use when the student uploads or points to course content and wants to know what to study, how topics connect, and what is most likely to be tested."
disable-model-invocation: false
user-invocable: true
effort: high
chains_well_with:
  - "srl-session-wrapper"
  - "deep-tutor"
  - "exam-generator"
  - "retrieve-first-gate"
tags: ["course-analysis", "syllabus", "exam-prep", "study-plan", "concept-map", "university"]
---

# Course Analyzer

## Purpose

Turn raw university course materials (PDFs, slides, lecture notes, labs/TDs, past exams) into an actionable, exam-oriented **Revision Blueprint**. Instead of passive summarization, this skill extracts *what gets tested*, *how concepts depend on each other*, and *in what order to revise* so the student focuses effort where it yields the highest exam score.

## When to Use

- The student provides or points to course files (syllabus, lectures, tutorials, past papers) before starting revision.
- The student asks "What's actually important in this course?", "How do these chapters fit together?", or "Make me a revision plan for my exam."

## Workflow

### Step 1 — Inventory Available Course Materials
1. Check the workspace for course folders, lecture files, slides, problem sets (TDs/TPs), and past exams.
2. Ask briefly (only if missing):
   - Exam date and format (MCQ, proofs, coding, open-book vs closed-book, duration).
   - Current familiarity level per major section (unseen, shaky, or confident) if not already known.
3. Explicitly note what materials are present vs missing (e.g., "I have Lectures 1–8, no past exams yet") — never guess syllabus coverage that isn't in the files.

### Step 2 — Extract Core Structure & Prerequisite Graph
For each module/chapter found in the materials:
- **Core Concepts & Definitions**: Key objects, terms, and formal definitions the student must be able to state or recognize.
- **Key Theorems / Laws / Techniques / Patterns**: Formulas, algorithms, or mechanisms, *including their exact preconditions/assumptions*.
- **Prerequisite Links**: Which foundational concepts block later chapters (e.g., "Eigenvalues -> Diagonalization -> Markov Chains / PCA").

### Step 3 — Exam Weighting & Question-Archetype Mapping
If past exams or problem sets exist, cross-reference them against lectures to classify topics by exam signal:
- **High-Yield Core (Must Master)**: Appears repeatedly across exams/TDs or acts as a foundation for multi-part problems.
- **Procedural / Calculation Staples**: Standard problem types that reward drilled fluency.
- **Proof / Theory / Edge-Case Traps**: Classic conceptual questions, counterexamples, or "state and prove / justify why" items.
- **Low-Yield / Peripheral**: Mentioned in passing; review only after core mastery.

Also list the **Exam Question Archetypes** (e.g., "Given a graph/system, determine X and prove optimality", "Trace code and identify complexity/bug").

### Step 4 — Build a Prioritized Revision Roadmap
Order the study plan strategically rather than strictly chronologically:
1. **Fix Foundation Blockers First**: Prerequisites that unlock multiple chapters.
2. **High-Yield + Low-Confidence Topics Next**: Maximum score gain per hour.
3. **Interleaved Mixed Practice**: Combine related topics once basics hold, mimicking real exam switching.
4. **Timed Unassisted Mock & Mistake Loop**: Schedule `exam-generator` + `mistake-analyzer` checkpoints before exam day.

Route each topic to the right follow-up skill:
- Conceptual theory -> `deep-tutor`
- Proofs, derivations, calculations -> `math-tutor`
- Code semantics, tracing, debugging -> `programming-tutor`
- Complexity, paradigms, invariants -> `algorithm-tutor`

## Output Format

Present a concise, scannable **Course Revision Blueprint** (or save it to a markdown file in the course folder if the student asks for a persistent study guide):

1. **Course Snapshot**: Scope analyzed, exam format (or gaps in info), and overall structure.
2. **Concept & Dependency Map**: A brief text tree or Mermaid `flowchart TD` showing how chapters/topics build on each other.
3. **Topic Priority Matrix**: Table with `Topic | Priority (High/Med/Low) | What Is Tested | Recommended Tutor Skill`.
4. **Common Exam Traps & Must-Know Preconditions**: Specific pitfalls observed in the course materials.
5. **Recommended First Session**: One concrete starting step (e.g., inviting `srl-session-wrapper` or `retrieve-first-gate` on the highest-priority blocker).

## Rules

- **Ground every claim in actual course files**: Cite specific lecture/file names when summarizing syllabus coverage or past-exam frequency.
- **No bloated textbook rewrites**: Extract structure, dependencies, and testability — leave deep teaching for the tutor skills.
- **Respect time constraints**: If the exam is soon (e.g., 48 hours away), explicitly offer a triage "80/20 Survival Plan" prioritizing high-yield problem archetypes over exhaustive coverage.

## Workspace Integration

- Read each subject's `cours/<subject>/INDEX.md` first (or generate/refresh it via `scripts/scan_courses.py`), and cite PDF page numbers / PPTX slide numbers for all course-derived claims.
- Separate course-derived content from external sources (with links) and save Revision Blueprints to `Study-Output/Summaries/`.
