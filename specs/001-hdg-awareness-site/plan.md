# Implementation Plan: HDG Awareness Site

**Branch**: `001-hdg-awareness-site` | **Date**: 2026-12-15 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-hdg-awareness-site/spec.md`

## Summary

A static, backend-less website that tells Srila Prabhupada's life story from the SRESTHA_8-16_V12
camp book, in English, Kannada, and Telugu, with a short multiple-choice quiz after each chapter that has one
in the source, a combined final score, and a certificate of completion for participants scoring 70%
or higher. Content (chapter text, quiz questions/options/answers, in all three languages) is authored once
as versioned JSON extracted from the source PDFs/DOCX, then rendered into plain static HTML pages
checked into the repo — no runtime backend, no client-side build step, no framework. Quiz scoring,
progress persistence, and certificate generation run entirely in the visitor's browser.

## Technical Context

**Language/Version**: HTML5 / CSS3 / vanilla JavaScript (ES2020+) for the shipped site. Python 3 for
one-time, dev-only content-extraction/page-generation scripts (not shipped to visitors).

**Primary Dependencies**: None at runtime (no JS framework, no CSS framework, no npm build). Dev-only:
Python standard library plus `python-docx` (read the Kannada `.docx`) and the already-available
`pdftotext`/`pdfinfo` (poppler) for PDF text extraction.

**Storage**: None server-side. Browser `sessionStorage` for in-progress quiz answers/scores (cleared
when the tab/session ends) and `localStorage` for the selected language preference, per FR-011/FR-014/FR-015.

**Testing**: A small Python content-validation script (every chapter has the required fields; every
quiz question has exactly 4 options and one valid correct-answer key; every English entity has a
Kannada and Telugu counterpart, warning rather than failing when one falls back to English) run
before each content update.
Manual QA against `quickstart.md` scenarios (reading flow, per-chapter quiz flow, language toggle,
70% threshold branching, certificate rendering, 360px mobile viewport) since there is no application
server or API to drive automated integration tests against.

**Target Platform**: Static files served by any static host (e.g., GitHub Pages, Netlify, S3) or
opened directly in a browser; must render correctly in current Chrome, Safari, Firefox, and Edge on
both mobile and desktop.

**Project Type**: Static multi-page website (no frontend/backend split — there is no backend).

**Performance Goals**: Each page (chapter, quiz, summary, certificate) interactive within ~2s on a
mid-range phone over typical 4G/camp wifi; navigating between chapters/quiz questions feels instant
(no network round-trip after the initial page load, since content is embedded static HTML).

**Constraints**: No server-side component of any kind (static hosting only, per constitution
Static-Site Simplicity). Chapter text MUST remain readable with JavaScript disabled (progressive
enhancement — per constitution Accessible & Device-Agnostic); only quiz scoring, progress
persistence, language-preference memory across pages, and certificate generation require JavaScript.
No tracking/analytics/ads (per constitution).

**Scale/Scope**: 13 chapters, 12 of them with a quiz (59 multiple-choice questions total), 3
languages (English, Kannada, Telugu). Small enough that every page can be a plain static file; no
pagination, search, or server capacity concerns.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Source Fidelity | Content authored once as versioned JSON extracted from the provided PDFs/DOCX (English and Kannada both extracted from real text layers; Telugu is a direct translation with no separate source document, reviewed for fidelity to the English/Kannada meaning); no invented facts/questions; one genuine source-book gap (a quiz question missing its answer options) excluded rather than guessed. | PASS |
| II. Static-Site Simplicity | No backend, no database, no JS framework, no client build step; plain HTML/CSS/JS, deployable as flat files. The one-time Python generation script is a dev tool, not something a visitor or host ever runs. | PASS |
| III. Accessible & Device-Agnostic | Chapter pages are statically generated with real text in the HTML (readable with JS off); responsive CSS for phones; language toggle implemented with a pure-CSS `:has()` + radio-button technique across all three languages so it works per-page even without JS; only quiz scoring/certificate/cross-page language memory need JS. | PASS |
| IV. Respectful, Devotional Tone | Enforced via content-authoring review against the source book during Phase 0/1, not a runtime concern. | PASS (process gate) |
| V. Verifiable, Honest Completion | Certificate only reachable via the 70%-threshold branch computed from actual latest per-chapter attempts (FR-005/006/007); no default-granted certificate. | PASS |
| Content & Technology Constraints | No tracking/analytics/ads; content pipeline is PDFs/DOCX → versioned JSON/HTML, not runtime PDF parsing; trilingual scope (amended 2026-12-15 from the original bilingual scope) explicitly stated in this feature's spec. | PASS |

No violations to justify; Complexity Tracking section is omitted.

**Post-implementation re-check**: All rows above re-verified PASS after the site was built, content-validated (13 chapters, 59 questions, all three languages structurally consistent via `scripts/validate_content.py`), and published live. No new violations were introduced.

**Post-Phase-1 re-check**: The Phase 1 design (`data-model.md`, `contracts/page-contracts.md`,
`quickstart.md`) introduces no server component, no third-party dependency, no tracking, and keeps
chapter text readable without JavaScript (contracts' CSS-only language toggle). All rows above still
PASS after design; no new entries needed.

## Project Structure

### Documentation (this feature)

```text
specs/001-hdg-awareness-site/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md         # Phase 1 output
├── contracts/            # Phase 1 output (UI/page contracts — no network API exists)
└── tasks.md              # Phase 2 output (/speckit-tasks — not created by /speckit-plan)
```

### Source Code (repository root)

```text
index.html                  # Home page: intro to Srila Prabhupada, chapter list, language toggle
chapters/
├── foundations-of-character.html
├── transformative-power-of-mentorship.html
├── ... one static HTML file per chapter (filename = chapter id), generated from content/data/*/chapters.json
quizzes/
├── foundations-of-character.html   # Only for chapters that have quiz questions
├── ... one static HTML file per chapter-with-a-quiz, generated from content/data/*/quizzes.json
summary.html                 # Combined score across chapters + certificate-eligibility branch
certificate.html             # Name entry + rendered, printable certificate
css/
└── styles.css                # Shared responsive styles, incl. the CSS `:has()` language-toggle rules
js/
├── i18n.js                   # Reads/writes the stored language preference, applies it on load
├── progress.js                # sessionStorage-backed per-chapter quiz state + combined scoring
├── quiz.js                    # Per-chapter quiz interaction/scoring logic
├── summary.js                 # Renders the combined summary + threshold branch
├── certificate.js             # Name validation + certificate rendering/print trigger
└── generated-quiz-meta.js     # Generated: per-quiz-chapter titles/urls/question-counts for JS use
content/
├── raw/
│   ├── source-english.txt     # pdftotext -layout extraction of the English PDF
│   └── source-kannada.txt     # Whole-document Kannada extraction (chapter titles only; see below)
└── data/
    ├── en/
    │   ├── chapters.json
    │   └── quizzes.json
    ├── kn/
    │   ├── chapters.json       # Transcribed via page-by-page `pdftotext -layout` (real text layer)
    │   └── quizzes.json
    └── te/
        ├── chapters.json       # Direct translation, no separate source document
        └── quizzes.json
scripts/                        # Dev-only, not shipped as part of the site
├── generate_pages.py           # content/data/*/*.json → index.html, chapters/*.html, quizzes/*.html, js/generated-quiz-meta.js
└── validate_content.py         # Schema/cross-language consistency checks over content/data/*/*.json
```

**Structure Decision**: Static multi-page site (no SPA router, no frontend/backend split). Content is
single-sourced as JSON and rendered once into committed static HTML by a dev-only Python script, so
the shipped site is just flat files with light client-side JS layered on top for quiz/certificate
interactivity and cross-page language memory.

**Deviation from the original plan**: `extract_kannada.py` and `build_content_json.py` were not built
as separate scripts. Whole-document Kannada extraction (`content/raw/source-kannada.txt`) turned out
to contain only chapter titles as real text, with lesson/quiz bodies appearing blank — but a later,
page-by-page `pdftotext -layout` pass found a real, clean Kannada text layer after all, so the
Kannada JSON was authored directly from that per-page extraction rather than through an intermediate
raw-text-curation script.

## Complexity Tracking

*No constitution violations — section intentionally left empty.*
