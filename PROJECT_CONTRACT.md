# InvoiceLens — PROJECT CONTRACT (v1.0)

**READ THIS FILE FIRST IN EVERY SESSION — BEFORE WRITING ANY CODE.**
This file is the authority. Chat memory is not.

---

## 0. Authority order (strict)

1. `docs/HANDOFF.md` — current state, exact next action, blockers
2. `docs/SCHEMA.md` — data + API + DB contract
3. `docs/RULES.md` — engineering rules
4. `docs/FACTS.md` — only verified facts
5. `docs/DECISIONS.md` — why we chose things
6. Chat history — **lowest priority, ignore if it conflicts with disk**

---

## 1. Project structure (STRICT — do not invent new locations)

```
D:\DataScience-Project\
├── PROJECT_CONTRACT.md        <- this file; read first, every session
├── README.md                  <- how to run (create in Phase 2)
├── .gitignore                 <- Phase 2
├── backend\
│   ├── app\                   <- ALL Python code only here
│   │   ├── config.py
│   │   ├── schemas.py
│   │   ├── preprocessing.py
│   │   ├── ocr_engine.py
│   │   ├── layout.py
│   │   ├── schema.py
│   │   ├── matcher.py
│   │   ├── validator.py
│   │   ├── rag.py
│   │   ├── store.py
│   │   ├── main.py
│   │   ├── smoke_test.py           <- automated OCR pipeline test on samples/
│   │   └── data\              <- local fallback JSON + templates (never in git)
│   ├── requirements.txt       <- Phase 2
│   ├── Dockerfile             <- Phase 5
│   └── render.yaml            <- Phase 5
├── frontend\                  <- React app only
│   ├── package.json           <- Phase 3
│   ├── vite.config.js         <- Phase 3
│   ├── index.html             <- Phase 3
│   └── src\                   <- components only
├── database\
│   └── schema.sql             <- Phase 4 (from docs/SCHEMA.md section D)
├── docs\
│   ├── BUILD_LOG.docx         <- SINGLE chronological build record (Word) — append only
│   ├── RULES.md               <- engineering rules
│   ├── SCHEMA.md              <- data contract
│   ├── HANDOFF.md             <- LIVE STATE — update after every work unit
│   ├── FACTS.md               <- verified facts + evidence only
│   ├── DECISIONS.md           <- decisions with date + reason
│   ├── CHANGELOG.md           <- what changed, when
│   └── OPEN_QUESTIONS.md      <- owner inputs pending
├── samples\                   <- anonymised sample invoices only
└── tools\                     <- downloaded tool installers (temporary, deleted after use)
```

**Rule S1:** No new top-level folder without updating this file first.
**Rule S2:** No code outside `backend/app` or `frontend/src`.
**Rule S3:** No file is considered real unless verified with `Test-Path` / `tree`.
**Rule S4 (STRICT — location lock):** Every project-related file, folder, document,
script, log, export or regeneration MUST be created **only inside `D:\DataScience-Project`**.
No temp folders, no Desktop, no `C:\Users\...`, no other drive. Temporary helper scripts
must also live here (e.g. `docs\`) and be deleted after use. Exception (historical only):
the synopsis already delivered to `C:\Users\intel\OneDrive\Desktop\InvoiceLens_Synopsis.docx`;
all future copies/regenerations go to `docs\` inside this root.
**Rule S5 (research-before-create):** Before creating ANY file/folder/package/config/deployment
artefact: research it, cross-check with at least one authoritative source or executed command,
record the evidence in `docs/FACTS.md`, then create. No creation from assumption.
**Rule S6 (single build log):** `docs/BUILD_LOG.docx` is the ONE chronological record of the
entire build, start to end. Every work unit is appended there with WHAT / WHY / HOW +
verification output. `docs/CHANGELOG.md` is its machine-readable mirror. Never create a
second build document. Never overwrite earlier entries — append only.

---

## 2. Phase order (STRICT — no skipping)

| Phase | Gate (must be true before next) |
|-------|--------------------------------|
| 0 — Design | RULES.md + SCHEMA.md + this contract exist (DONE) |
| 1 — Schema lock | Owner confirms exact 30 columns, language, sample invoices |
| 2 — Backend | API runs locally with ZERO cloud credentials; matcher tested on mock words |
| 3 — Frontend | React upload + review + confirm pages talk to local API |
| 4 — Integration | 3 real sample invoices processed end-to-end, accuracy logged |
| 5 — Deploy | Vercel + Render + Supabase live, health ping configured |
| 6 — Report | 6 slides + report sections from actual measured outputs |

**Rule P1:** Never write Phase 3+ code while Phase 1 gate is false.
**Rule P2:** If a gate fails, stop and record it in HANDOFF — do not guess past it.

---

## 3. Anti-hallucination rules (STRICT)

- **H1** Never invent a column name, alias, endpoint, file path, library, dataset or paper. If unsure → write `[UNVERIFIED]` + add to `docs/OPEN_QUESTIONS.md`.
- **H2** Never claim a file exists without a `Test-Path` / `tree` check in this session.
- **H3** Never claim an import/package works without running it. Record the actual command output.
- **H4** Never report accuracy, metrics or results that were not produced by an executed script. No "about 90%".
- **H5** Never say "done" without a verification command + output written to `docs/CHANGELOG.md`.
- **H6** Never overwrite an existing file without reading it first.
- **H7** Never assume a path like Desktop — verify it. (Verified: `C:\Users\intel\OneDrive\Desktop`.)
- **H8** Version-specific claims (limits, APIs) must have a source link in `docs/FACTS.md`.
- **H9** Code must match `docs/SCHEMA.md`. If they differ, update the doc first, then code.
- **H10** DRAFT ≠ CONFIRMED. Every doc block carries a status marker.
- **H11** If a command fails, paste the exact error into CHANGELOG and stop. No silent workarounds.
- **H12** Do not fill missing invoice fields with guesses. Empty stays empty.
- **H13** Do not use chat memory for dates/deadlines; use user-provided text or system date.
- **H14** When resuming after any break: read HANDOFF → FACTS → relevant doc. Never "continue from memory".
- **H15** If a rule conflicts with a user request, ask the user explicitly before changing the rule.
- **H16** Research gate: if a creation has no source/command evidence in FACTS.md, it must not be created (Rule S5).
- **H17** Never write a build log entry claiming work that was not actually executed and verified.

---

## 4. Session protocol (every session, no exceptions)

**START:**
1. Read `PROJECT_CONTRACT.md`
2. Read `docs/HANDOFF.md`
3. Read `docs/FACTS.md`
4. Check the exact files involved (`tree` / `Test-Path`)
5. Read the latest entries of `docs/BUILD_LOG.docx`
6. State the single next action from HANDOFF

**END (before stopping for any reason):**
1. Update `docs/HANDOFF.md`: phase, verified done, partially done, exact next action, blockers
2. Append the work unit to `docs/BUILD_LOG.docx` (WHAT / WHY / HOW + verification output)
3. Update `docs/CHANGELOG.md`: machine-readable mirror
4. Add any new verified fact to `docs/FACTS.md`
5. Add any uncertainty to `docs/OPEN_QUESTIONS.md`

---

## 5. Daily-limit / context-break protocol

- All state lives **on disk** in HANDOFF.md — nothing important stays only in chat.
- Work in **small atomic units**: one file or one command → verify → log → next.
- If a limit hits mid-unit: the last logged state is the truth. Next session re-reads HANDOFF and resumes from the exact "Next action" line.
- Never leave a half-edited file unlogged. If interrupted, HANDOFF says which file is incomplete.
- Environment facts (paths, installed packages, verified limits) are in FACTS.md — never re-derive from memory.

---

## 6. Verification commands

| Check | Command |
|-------|---------|
| Files exist | `cmd /c tree /F "D:\DataScience-Project"` |
| Python syntax | `& "C:\Users\intel\anaconda3\python.exe" -m py_compile <file.py>` |
| Module import | `...python.exe -c "import <module>"` |
| API health | `& "C:\Users\intel\anaconda3\python.exe" -c "from app.main import app; print(app.title)"` (workdir `backend`) |
| Field matcher (offline) | mock `KeyValue` list → `map_fields()` → assert 30-schema membership |
| Frontend build | `npm run build` (workdir `frontend`) |

---

## 7. Status markers used in docs

`VERIFIED` = command output exists · `CONFIRMED` = owner approved · `DRAFT` = proposal only · `BLOCKED` = waiting on owner · `[UNVERIFIED]` = must not be used as truth.
