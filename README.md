# AI University Study System (`C:\University-AI`)

A local-first university tutoring, course organization, mock-exam, Anki flashcard, and progress-tracking system designed for **cloud AI models only** in Google Antigravity.

---

## Architecture & Directory Layout

```text
C:\University-AI\
├── AGENTS.md                   # Always-on tutoring, citation, math-check & honesty rules
├── .agents\skills\             # 7 domain tutor/exam skills + 13 student-learning skills
├── cours\                      # Your course PDFs, slides, TDs/TPs, and generated INDEX.md files
├── Templates\                  # Reusable templates (notes, corrections, exams, keys, flashcards)
├── Study-Output\
│   ├── Summaries\              # Chapter notes & Course Revision Blueprints
│   ├── Exercises\              # Practice drills & problem sets
│   ├── Corrections\            # Step-by-step error analyses & code/math fixes
│   ├── Flashcards\             # Atomic Q&A JSON batches staged before Anki sync
│   ├── Mock-Exams\             # Separate exam papers (<id>.md) & locked answer keys
│   └── Diagrams\               # Mermaid flowcharts, concept maps & memory diagrams
├── Progress\
│   ├── Dashboard.json          # Structured real progress state (no fabricated metrics)
│   ├── Weak-Topics.md          # Active traps, root causes & 10-second prevention checks
│   ├── Exam-Calendar.md        # Upcoming exam schedule
│   └── Study-History.md        # Chronological log of real study & exam sessions
├── Dashboard\
│   ├── index.html              # Responsive local dashboard (works without a backend)
│   ├── style.css
│   ├── app.js
│   └── dashboard-data.js       # Auto-synced snapshot for file:// offline loading
└── scripts\
    ├── scan_courses.py         # Scans cours/, updates INDEX.md & Dashboard.json
    ├── extract_material.py     # Extracts PDF/PPTX/DOCX with exact page/slide citations
    ├── exam_engine.py          # Creates locked exams, grades attempts, updates Weak-Topics.md
    ├── progress_manager.py     # Updates chapter status, study sessions & exam calendar
    ├── anki_sync.py            # Duplicate-safe AnkiConnect helper (--confirm required)
    └── verify_system.py        # Automated Phase 8 verification suite
```

---

## Prerequisites & Configuration

- **OS**: Windows with PowerShell 5.1+
- **Runtimes**: Node.js `v24+` (`npm`/`npx`), Python `3.14+`, Git, C/C++ (`gcc`/`g++`), Java (`javac`/`java`)
- **Python packages**: `pymupdf`, `pdfplumber`, `python-pptx`, `python-docx`, `openpyxl`, `numpy`, `requests`, `sympy`
- **Anki Integration**:
  - Anki Desktop running with the **AnkiConnect** add-on listening on `http://127.0.0.1:8765`.
  - Global Antigravity MCP config (`C:\Users\yassi\.gemini\config\mcp_config.json`) defines `github-mcp-server`, `filesystem`, and `anki` (`@ankimcp/anki-mcp-server`) inside `"mcpServers"`.
  - **Note**: After editing `mcp_config.json`, reload MCP servers or restart Antigravity so the IDE attaches the updated servers.

---

## Daily Usage Workflows

### 1. Re-scan New Course Files
Whenever you add new PDFs, slides, or TDs into `cours\`:
```powershell
python scripts\scan_courses.py
```
This refreshes every `cours\<subject>\INDEX.md`, `Progress\Dashboard.json`, and `Dashboard\dashboard-data.js` while preserving your existing chapter completion statuses and scores.

### 2. Extract Cited Course Content (PDF / PPTX / DOCX)
```powershell
python scripts\extract_material.py "cours\Graphes et algorithmes\cours\part1.pdf" --pages 1-5
python scripts\extract_material.py "cours\ingenierie des bases de donnees\cours\chapitre_les_curseurs.pptx" --slides 1-4
```
Note: `--pages` and `--slides` are aliases (both accept 1-indexed ranges such as `1-4,7`).

### 3. Tutoring & Skills
Invoke or describe your goal naturally in chat; `AGENTS.md` enforces step-by-step teaching, terminology-first definitions, page/slide citations, independent math verification, and original-code preservation:
- **Conceptual deep dive**: `deep-tutor` + `retrieve-first-gate`
- **Course revision blueprint**: `course-analyzer`
- **Math & proofs**: `math-tutor`
- **Code tracing & debugging**: `programming-tutor`
- **Algorithms & complexity**: `algorithm-tutor`
- **Mock exams & post-mortem**: `exam-generator` + `mistake-analyzer`

### 4. Mock Exam Engine
- Create an exam from a JSON spec (creates `<exam-id>.md` and separate locked `<exam-id>-ANSWER-KEY.md`):
  ```powershell
  python scripts\exam_engine.py create path\to\exam-spec.json
  ```
- Attempting `reveal` before grading is blocked:
  ```powershell
  python scripts\exam_engine.py reveal EXAM-ID
  ```
- Grade a submitted attempt (updates `Dashboard.json`, `Weak-Topics.md`, `Study-History.md`, and unlocks the key):
  ```powershell
  python scripts\exam_engine.py grade --exam-id EXAM-ID --score 15 --max-score 20 --weak-json '[{"topic":"...","category":"Conceptual Gap","prevention_rule":"..."}]'
  ```

### 5. Anki Flashcards (Duplicate-Safe & Confirmation-Gated)
1. Check AnkiConnect & existing decks:
   ```powershell
   python scripts\anki_sync.py status
   ```
2. Preview duplicates before touching Anki:
   ```powershell
   python scripts\anki_sync.py preview Study-Output\Flashcards\my-cards.json
   ```
3. Sync only after confirming the deck and cards:
   ```powershell
   python scripts\anki_sync.py sync Study-Output\Flashcards\my-cards.json --confirm
   ```

### 6. Open the Local Study Dashboard
Open `Dashboard\index.html` directly in your browser (works offline via `file://` using `Dashboard\dashboard-data.js` and `localStorage`).
- Use **Save to JSON** to write edits back to `Progress\Dashboard.json` (via File System Access API or JSON download).
- Use **Open Dashboard.json** to load an updated JSON file at any time.

---

## Verification & Troubleshooting

Run the full automated verification suite:
```powershell
python scripts\verify_system.py
```

### Common Issues
- **Anki tools not showing in Antigravity**: Ensure Anki Desktop is open with AnkiConnect on port `8765`, verify `C:\Users\yassi\.gemini\config\mcp_config.json` nests `"anki"` under `"mcpServers"`, and restart/reload Antigravity MCP servers.
- **Dashboard shows old progress after CLI updates**: Click **Reload** in the dashboard top bar (clears unsaved browser draft so the latest `dashboard-data.js` / `Dashboard.json` loads).
- **Empty text from a scanned PDF**: Some university PDFs are image scans; check `extract_material.py` output—if text is empty, convert/OCR or share screenshots of the page rather than guessing content.
