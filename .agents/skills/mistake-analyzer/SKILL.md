---
name: mistake-analyzer
description: "Perform deep post-mortem analysis on exam mistakes, failed practice problems, and wrong assignments. Classifies root causes beyond 'careless error', pinpoints the exact reasoning divergence, builds a personal Trap & Prevention Checklist, and schedules verification drills. Use after grading a mock exam or whenever the student wants to learn from their mistakes."
disable-model-invocation: false
user-invocable: true
effort: high
chains_well_with:
  - "stuck-and-error-diagnosis-coach"
  - "exam-generator"
  - "transfer-bridge"
  - "confidence-calibration-check"
  - "fading-manager"
tags: ["mistake-analysis", "error-log", "post-mortem", "exam-review", "metacognition", "university"]
---

# Mistake Analyzer

## Purpose

Turn lost points on past exams, quizzes, and problem sets into permanent score gains. Most students glance at a solution, think *"oh, silly mistake, I get it now,"* and repeat the exact same error on exam day. This skill diagnoses **why** the mistake happened, repairs the faulty rule or missing sanity check, and verifies the fix with a targeted re-test.

## When to Use

- After completing a mock exam (`exam-generator`), past paper, or graded homework/midterm.
- The student shares one or more wrong answers and asks "Why do I keep losing marks?" or "Review my mistakes."

## Post-Mortem Protocol

### Step 1 — Gather the Evidence (Per Mistake)
For each missed or partial-credit problem, collect (or inspect from workspace/chat):
1. The **exact problem statement**
2. The **student's actual attempt** (what they wrote/thought, not just "I got it wrong")
3. The **expected solution / grading rubric** (if missing, derive it cleanly)

If the student hasn't explained *what they were thinking* when they made the error, ask briefly (aligned with `stuck-and-error-diagnosis-coach`): *"At step X, what made you choose this path?"*

### Step 2 — Pinpoint the Divergence & Classify Root Cause
Locate the **exact first line/decision** where reasoning went off-track, then classify using a 5-category taxonomy (never stop at "careless mistake"):

1. **Conceptual Gap**: Wrong mental model, confused two similar concepts, or forgot/misapplied a theorem's hypothesis (e.g., used L'Hôpital when not indeterminate, assumed independence, confused $O$ and $\Theta$).
2. **Strategic / Cue-Recognition Error**: Knew the tools individually, but misread the problem cues and picked the wrong method (e.g., Greedy instead of DP, wrong integration technique, wrong test statistic).
3. **Representational / Setup Error**: Misread a constraint, swapped quantifiers, drew the wrong diagram/coordinate frame, wrong DP state definition, or off-by-one indexing.
4. **Procedural / Execution Slip**: Valid plan, arithmetic/sign/algebra/syntax slip — *plus* diagnose why no sanity check caught it (e.g., didn't plug in $n=1$, didn't check dimensions or determinant sign).
5. **Exam-Craft / Metacognitive Error**: Rushed under time pressure, misread "NOT" / "at least", skipped edge cases, or had high confidence in a false intuition (false fluency).

### Step 3 — Repair the Rule & Create a Prevention Trigger
For every significant mistake, formulate a concrete **If-Then Prevention Rule**:
- **Wrong Rule / Habit**: *"I saw 'shortest' and immediately used Dijkstra."*
- **Corrected Rule**: *"If edge weights can be negative, Dijkstra's greedy invariant fails -> check weight sign before choosing Dijkstra vs Bellman-Ford."*
- **10-Second Sanity Check**: One fast exam-room check that would have caught this error before moving on.

### Step 4 — Aggregate Patterns (When Analyzing Multiple Mistakes)
When reviewing a full exam or multiple problems, produce a **Mistake Pattern Summary**:
- Group errors by root-cause category and topic.
- Compute **recoverable points**: *"X out of Y lost marks came from just 2 recurring habits (missing edge cases + unchecked theorem conditions)."*
- Rank the **Top 3 High-Leverage Fixes** before the next study session or exam.

### Step 5 — Verify the Repair (Do Not Just Nod and Move On)
Never end at passive reflection ("reading the correction feels obvious"):
- Give **1 short targeted re-test / near-transfer problem** (`transfer-bridge`) that specifically triggers the exact trap the student just fell into.
- Require an unassisted attempt on that trap. If the student asks to keep a persistent **Mistake Log** (e.g., `mistake-log.md` in their course folder), append the structured entries cleanly so future sessions can revisit them.

## Output Format

Keep individual analyses crisp and structured:
- **Question / Topic**
- **Divergence Point**: Exact step where it broke
- **Root Cause Category**: (Conceptual / Strategic / Setup / Execution + Missing Check / Exam-Craft)
- **What Happened vs Why It Failed**
- **Prevention Rule & 10-Second Check**
- **Verification Mini-Drill**: 1 targeted check question to prove the trap is neutralized

## Workspace Integration

- Save detailed post-mortems (using `Templates/Exercise-Correction-Template.md`) in `Study-Output/Corrections/`.
- Update `Progress/Weak-Topics.md` and `Progress/Dashboard.json` with verified error patterns, and propose targeted Anki cards in `Study-Output/Flashcards/` (confirm before syncing to Anki).
