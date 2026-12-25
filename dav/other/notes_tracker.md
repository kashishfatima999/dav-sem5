# DAV Exam Prep & Notes Progress Tracker

_Workspace: `C:\Users\Dell\Downloads\dav` · Course: **DS-3001 Data Analysis and Visualization** (FAST NUCES Lahore) · Tracker started 2026-09-20_

---

## Syllabus & Exam Audit

### Focus Chapters (as referenced in `syllabus dav.txt`)
The syllabus references **three different books**, each with its own "Chapter 1 / 2 / 3". All are in scope:

| Week | Topic | Reference chapters | Local source file |
|---|---|---|---|
| 1 | Introduction / why visualize | Storytelling with Data – Intro; Anscombe's quartet | `01 Data Analysis and Visualization Introduction.pptx.pdf` |
| 2 | Data Analysis Lifecycle, Data Preparation, EDA | **Veridical Data Science – Ch 1, 2, 4, 5** | `02/03/04 *.pptx.pdf` |
| 3 | Warehouse → Lake → Lakehouse, Medallion | **Delta Lake: The Definitive Guide – Ch 1**; **Building Medallion Architectures – Ch 3** | `ch01.html`, `ch03.html`, `030521-2-The-Delta-Lake-Series...pdf` |
| 4 | Distributed processing: MapReduce, DFS, DAG, Hadoop, Spark | **Learning Spark 2nd Ed – Ch 1, 2, 3** | `Learning Spark- 2nd Edition.pdf` |
| 5 | RDDs, DataFrames, lazy evaluation, jobs/stages/tasks, pitfalls | **Learning Spark 2nd Ed – Ch 1, 2, 3** | `Learning Spark- 2nd Edition.pdf` |

### Past Paper Trends (from `DAV Mid 1 Fall 2024.pdf` + 4 quiz solution papers)

**A. Quiz format — 10 MCQs, two parallel versions (A / B), ~1 mark each, answer written in `Answer [ ]`.**

- **Quiz 1 (A & B)** — 100% Veridical Data Science. Recurring targets:
  - PCS framework letter-by-letter (**P**redictability, **C**omputability, **S**tability) — asked in *both* A and B with different letters. **Near-certain repeat.**
  - The **three realms** (real-world / data / algorithmic) and what bridges them (measurement & data collection).
  - **DSLC ordering** questions ("what comes first?", "what follows data acquisition?") — answers: Question Formulation first; Data Cleaning follows acquisition.
  - **Iterative nature** of DSLC + "what to do if data can't answer the question" → refine question / acquire new data.
  - **Tidy data** definition (variable = column, observation = row).
  - **Reproducibility** of cleaning (functions/scripts; why Excel hand-edits are bad).
  - **EDA vs Explanatory** analysis (discover for self vs communicate to audience).
  - **Chart choice for one continuous variable → histogram.**
  - **Domain knowledge is crucial at every stage.**
- **Quiz 2 (A & B)** — 100% Lakehouse / Delta Lake / Medallion. Recurring targets:
  - **BASE vs ACID** (unmanaged data lakes = BASE).
  - `_delta_log/` with **ordered JSON commit files**; **checkpoints every 10 transactions** (Parquet).
  - Transaction log as **single source of truth** shielding readers from partial writes / orphan files.
  - **Copy-on-write + tombstone (soft delete)** for DELETE/UPDATE; **VACUUM** physically removes and thereby **limits time travel**.
  - **OPTIMIZE** solves the **small-file problem**.
  - Medallion layers as **logical, not physical**; Bronze = raw/immutable source of truth; Silver = cleansed/standardized source-oriented; Gold = curated/aggregated business-ready.
  - **Landing / pre-Bronze zone** purpose (decompress, metadata, API-error protection).
  - **Append vs merge (upsert)**; incremental vs full load **trade-off = pipeline state complexity**.
  - **Schema enforcement vs schema evolution**; schema drift handled **Bronze → Silver**.
  - **Idempotency**; **OBT vs Star Schema** in Gold; **premature cross-source joins discouraged in Silver**.
  - "Which is **NOT** an advantage" distractor pattern appears in both papers.
- **Mid 1 Fall 2024 (DS3001, 1 hr, 40 marks, 3 questions)** — hand-worked **numerical** paper, "show all working":
  - **Q1 (20 marks)** — one messy table (`Year of Birth, Gender, Weight, Working hours, Work Experience, Salary`) driving three sub-parts:
    1. **Linear-regression imputation** of missing `Salary` from `Working hours` — fit `y = mx + c` by least squares (worked answer: m = 1.626, c = 13.178 → impute 52.20 and 34.31). (10)
    2. **IQR outlier detection** on `Work Experience` (worked answer: IQR = 20, LB = −25, UB = 55 → outliers −29 and 129). (5)
    3. **Min–max scaling** of `Weight` to [0,1] using `(v − min)/(max − min) × (newmax − newmin) + newmin` → `(v − 19)/75`. (5)
  - **Q2 (10 marks)** — histogram equalisation table (r_k, n_k, p_r, CDF, equalised level, final value) + draw before/after histograms.
  - **Q3 (10 marks)** — apply a 3×3 **weighted median filter** to a 4×4 image with **mirror/reflection padding**, same output size.
  - ⚠️ **Note:** Q2 and Q3 belong to the *previous* (image-processing) edition of DS-3001. The 2025 syllabus replaced them with Lakehouse/Spark content. **Q1's style — messy table + imputation + IQR + scaling, marks for working — is the reusable pattern** and is drilled in Module 03.

**C. Style signature to prepare for:** MCQ stems quote the book (“According to Chapter 5…”), use *NOT/EXCEPT* distractors, contrast near-synonyms (JSON vs Parquet, enforcement vs evolution, append vs merge, EDA vs explanatory), and pose one-line scenarios. Long questions demand **shown working** on small hand-sized datasets.

### Design System (matched from `davnoteschap1,3.html`)
- Dark lakehouse palette: `--bg #0b1622`, `--surface #122536`, `--line #24435f`, accent `--teal #4fb8ae`, medallion `--bronze #b3814b` / `--silver #b9c3cb` / `--gold #d9a441`, `--danger #e0685a`, `--success #5cc28f`, `--radius 6px`.
- Typography: **Source Serif 4** headings, **Inter** body, **IBM Plex Mono** for tags/counters/code.
- Layout: `.wrap` max-width centred column, radial background wash, bronze→silver→gold gradient `.divider`, gradient `.mark` brand chip.
- Components reused: `.mode-card`, `.q-card`, `.option` (+ `.correct` / `.incorrect`), `.feedback`, `.badge`, `.flash-card`, `table.breakdown`, `button.primary` (bronze→gold gradient) / `button.ghost`.
- Interactivity reused: vanilla JS, no framework, no build step; click-to-reveal flashcards and click-to-toggle answer keys with explanation blocks.

---

## Module File Checklist

- [x] Module 00: Index / Study Hub → `DAV_00_Index.html`  ✅ written
- [x] Module 01: Why Visualize — Anscombe, Misleading Charts & Veridical Data Science → `DAV_Module_01_Visualization_Foundations.html`  ✅ written
- [x] Module 02: The Data Analysis Lifecycle (DSLC) & PCS Framework → `DAV_Module_02_Data_Analysis_Lifecycle.html`  ✅ written
- [x] Module 03: Data Preparation — Cleaning, Preprocessing & Exam Numericals → `DAV_Module_03_Data_Preparation.html`  ✅ written
- [x] Module 04: Exploratory Data Analysis & Chart Selection → `DAV_Module_04_Exploratory_Data_Analysis.html`  ✅ written
- [x] Module 05: Warehouse → Lake → Lakehouse & Delta Lake Internals → `DAV_Module_05_Lakehouse_Delta.html`  ✅ written
- [x] Module 06: Medallion Architecture (Bronze / Silver / Gold) → `DAV_Module_06_Medallion_Architecture.html`  ✅ written
- [x] Module 07: Distributed Data Processing — MapReduce, DFS, DAG, Spark → `DAV_Module_07_Distributed_Processing.html`  ✅ written
- [x] Module 08: Spark Structured APIs — RDD, DataFrame, Lazy Eval, Catalyst → `DAV_Module_08_Spark_Structured_APIs.html`  ✅ written

_Each module contains 5 sections: 1) Core Conceptual Notes · 2) Coding Templates & Patterns · 3) Active-Recall Flashcards · 4) Interactive Quiz · 5) Past-Paper Practice & Exam Scenarios._

---

## Build Status — COMPLETE ✅

All 9 HTML files written to `C:\Users\Dell\Downloads\dav\`, validated for markup balance,
SVG well-formedness, and JavaScript execution.

| File | Size | Flashcards | MCQs | Past-paper items |
|---|---|---|---|---|
| `DAV_00_Index.html` | 36 KB | — | — | past-paper intel + 7-day plan |
| `DAV_Module_01_Visualization_Foundations.html` | 93 KB | 20 | 14 | 7 |
| `DAV_Module_02_Data_Analysis_Lifecycle.html` | 91 KB | 20 | 15 | 6 |
| `DAV_Module_03_Data_Preparation.html` | 110 KB | 22 | 16 | 7 |
| `DAV_Module_04_Exploratory_Data_Analysis.html` | 103 KB | 20 | 15 | 6 |
| `DAV_Module_05_Lakehouse_Delta.html` | 112 KB | 24 | 18 | 6 |
| `DAV_Module_06_Medallion_Architecture.html` | 119 KB | 24 | 18 | 5 |
| `DAV_Module_07_Distributed_Processing.html` | 104 KB | 22 | 16 | 5 |
| `DAV_Module_08_Spark_Structured_APIs.html` | 121 KB | 24 | 18 | 6 |
| **Total** | **~889 KB** | **176** | **130** | **48** |

### Verification performed
- **Structure:** all 9 files — doctype, closed `</html>`, exactly 5 `<section class="block">` per module, no leftover template placeholders, back-link to the index present.
- **Markup:** tag-balance check across all files (excluding `<pre>`/`<script>`/`<style>`) — balanced; every `<svg>` matched by `</svg>` (9 inline SVG diagrams total).
- **JavaScript:** every module's script block executed in a stubbed DOM. Quiz engine renders, scores and advances correctly in all 8.
- **Quiz data:** all 130 questions validated — question text present, ≥2 options, answer index in range, explanation and category tag present.
- **Anti-gaming fix:** the correct answer originally clustered at position B (79 of 130). The engine now **shuffles option order at runtime** and remaps the answer index; 5,200 randomised shuffles verified to preserve the correct answer's *text*. All 23 explanations that referenced option letters ("Option C is…") were rewritten to reference content instead, so they stay correct under shuffling.
- **Past-paper arithmetic:** Mid 1 Q1 recomputed independently and matches the marked solution exactly — m = 1.6263, c = 13.1785, imputed 52.21 / 34.32; Q1 = 5, Q3 = 25, IQR = 20, LB = −25, UB = 55, outliers −29 and 129; weight min 19 / max 94, scaled column 1.0000, 0.4667, 0.5867, 0.4800, 0.9867, 0.3467, 0.5867, 0.2933, 0.0000, 0.1067, 0.3067.

### Design system conformance
Every file embeds the same inline CSS derived from `davnoteschap1,3.html`: identical custom-property
palette, the Source Serif 4 / Inter / IBM Plex Mono typography stack, the bronze→silver→gold gradient
divider and brand chip, and the reused `.q-card` / `.option` / `.feedback` / `.badge` / `.breakdown` /
`button.primary` / `button.ghost` components. Interactivity is vanilla JS with no build step, matching
the original file's click-to-reveal pattern. Files are fully standalone (only the Google Fonts link is
external) and include a print stylesheet that expands all collapsed answers.

### Known scope note
`DAV Mid 1 Fall 2024.pdf` is a scanned CamScanner document with no text layer; it was read by
extracting the embedded JPEGs and reading them as images. Its **Q2 (histogram equalisation)** and
**Q3 (weighted median filter)** come from the prior image-processing edition of DS-3001 and are
**outside the current syllabus** — this is flagged in the index and in Module 03 rather than being
taught as live material. Q1's structure *is* current and is reproduced in full.

---

## Addendum — `finalbossmid1.html` (capstone test)

A tenth file added on request: a concise whole-course overview plus a two-hour, 100-mark capstone paper.

**Structure** — `Part 0` compresses all eight modules into eight dense blocks (≈15 min read), then:

| Section | Content | Marks | Suggested time |
|---|---|---|---|
| A | 20 MCQs, auto-graded, every distractor taken from a real past-paper trap | 20 | 25 min |
| B | One messy 12-row table → regression imputation, IQR, scaling to [−1,1], z-score | 30 | 40 min |
| C | 4 short conceptual (PCS; DELETE/OPTIMIZE/VACUUM; layer placement; lazy evaluation) | 24 | 25 min |
| D | 2 applied scenarios (Spark job/stage/task analysis; 3-symptom pipeline diagnosis) | 26 | 30 min |
| | **Total** | **100** | **120 min** |

**Features:** sticky exam bar with a live 2-hour countdown (start/pause/reset, amber at 15 min, red on overtime), auto-graded Section A with per-question explanations, per-criterion self-award inputs for Sections B–D that tally into a live score, a final score panel with verdict, and a print stylesheet that expands every solution.

### Section B design — deliberately harder than the real Mid 1
Three traps were engineered in, each targeting a distinct misconception:

1. **An invalid predictor that must be excluded before fitting.** ID 5 has `hours = 200` (impossible in a 168-hour week). Excluding it gives **m = 1.2, c = 6** exactly, imputing **39.6** and **63.6**. Including it gives m = 0.0926, c = 46.63 and imputes 49.23 — the slope flattens by over 90% from one leverage point.
2. **An IQR outlier that is not a data error, and a data error that is not an IQR outlier.** With n = 12 (even): Q1 = 10, Q3 = 32, IQR = 22, fences **−23 / 65**. Only **96** is flagged. **−6 months is domain-impossible yet sits inside the lower fence** — so the IQR rule misses it entirely. Full marks require stating both directions of that asymmetry.
3. **Scaling to [−1, 1], not [0, 1].** Dropping the `× (newmax − newmin) + newmin` tail yields plausible-looking but wrong values; age 42 landing on 0.5 instead of 0 is the tell. Checks: min → −1, max → +1, midpoint → 0.
4. Plus a **population-vs-sample σ** sub-part: values 2,4,4,4,5,5,7,9 give μ = 5, SS = 32, **σ = 2** (population) vs s = 2.1381 (sample) → z(9) = 2.0 or 1.871 depending on the choice.

All values were recomputed independently before being written into the marking scheme.

### Verification performed
- Markup balanced; no broken internal links; no placeholders (checked alongside the other 9 files).
- Script executed in a stubbed DOM: **perfect paper scores exactly 100/100**, blank paper **0/100**, partial paper tallies correctly; self-award inputs clamp to their per-criterion maxima and sum to exactly **80**.
- Timer formats correctly at 2:00:00, 0:15:00, 0:00:00 and into negative overtime.
- **Option shuffling:** the authored answer key clustered at position B (12 of 20). Options are now shuffled per sitting; across **10,000 shuffled questions** the correct answer's *text* was preserved every time, the answer moved off its authored position **75%** of the time, and the position spread is now even (~25% each). No explanation references an option letter, so all remain correct under shuffling.

`DAV_00_Index.html` now links to the capstone above the "also in this folder" note.
