# Implementation Plan: HDG Awareness Site

**Branch**: `001-hdg-awareness-site` | **Date**: 2026-12-15 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-hdg-awareness-site/spec.md`

## Summary

A static, backend-less website that tells Srila Prabhupada's life story from the SRESTHA_8-16_V12
camp book, in English and Kannada, with a short multiple-choice quiz after each chapter that has one
in the source, a combined final score, and a certificate of completion for participants scoring 70%
or higher. Content (chapter text, quiz questions/options/answers, in both languages) is authored once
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
Kannada counterpart or an explicit "pending translation" marker) run before each content update.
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

**Scale/Scope**: ~13 chapters, ~10 of them with a quiz (~35-45 multiple-choice questions total), 2
languages (English, Kannada). Small enough that every page can be a plain static file; no pagination,
search, or server capacity concerns.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Source Fidelity | Content authored once as versioned JSON extracted from the provided PDFs/DOCX (English already extracted to `content/raw/source-english.txt`; Kannada extraction is a Phase-0/implementation task); no invented facts/questions; gaps flagged, not guessed. | PASS |
| II. Static-Site Simplicity | No backend, no database, no JS framework, no client build step; plain HTML/CSS/JS, deployable as flat files. The one-time Python generation script is a dev tool, not something a visitor or host ever runs. | PASS |
| III. Accessible & Device-Agnostic | Chapter pages are statically generated with real text in the HTML (readable with JS off); responsive CSS for phones; language toggle implemented with a pure-CSS radio-button technique so it works per-page even without JS; only quiz scoring/certificate/cross-page language memory need JS. | PASS |
| IV. Respectful, Devotional Tone | Enforced via content-authoring review against the source book during Phase 0/1, not a runtime concern. | PASS (process gate) |
| V. Verifiable, Honest Completion | Certificate only reachable via the 70%-threshold branch computed from actual latest per-chapter attempts (FR-005/006/007); no default-granted certificate. | PASS |
| Content & Technology Constraints | No tracking/analytics/ads; content pipeline is PDFs/DOCX → versioned JSON/HTML, not runtime PDF parsing; bilingual scope explicitly stated in this feature's spec, matching the constitution's allowance. | PASS |

No violations to justify; Complexity Tracking section is omitted.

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
├── 01-foundations-of-character.html
├── 02-transformative-power-of-mentorship.html
├── ... one static HTML file per chapter, generated from content/data/*/chapters.json
quizzes/
├── 01-foundations-of-character.html   # Only for chapters that have quiz questions
├── ... one static HTML file per chapter-with-a-quiz, generated from content/data/*/quizzes.json
summary.html                 # Combined score across chapters + certificate-eligibility branch
certificate.html             # Name entry + rendered, printable certificate
css/
└── styles.css                # Shared responsive styles, incl. the CSS-only language-toggle rules
js/
├── i18n.js                   # Reads/writes the stored language preference, applies it on load
├── progress.js                # sessionStorage-backed per-chapter quiz state + combined scoring
├── quiz.js                    # Per-chapter quiz interaction/scoring logic
├── summary.js                 # Renders the combined summary + threshold branch
└── certificate.js             # Name validation + certificate rendering/print trigger
content/
├── raw/
│   ├── source-english.txt     # Already extracted via pdftotext (existing)
│   └── source-kannada.txt     # Kannada extraction, added in Phase 0/implementation
└── data/
    ├── en/
    │   ├── chapters.json
    │   └── quizzes.json
    └── kn/
        ├── chapters.json
        └── quizzes.json
scripts/                        # Dev-only, not shipped as part of the site
├── extract_kannada.py          # PDF/DOCX → content/raw/source-kannada.txt
├── build_content_json.py       # content/raw/*.txt (manually curated) → content/data/*/*.json
├── generate_pages.py           # content/data/*/*.json → index.html, chapters/*.html, quizzes/*.html
└── validate_content.py         # Schema/consistency checks over content/data/*/*.json
```

**Structure Decision**: Static multi-page site (no SPA router, no frontend/backend split). Content is
single-sourced as JSON and rendered once into committed static HTML by a dev-only Python script, so
the shipped site is just flat files with light client-side JS layered on top for quiz/certificate
interactivity and cross-page language memory.

## Complexity Tracking

*No constitution violations — section intentionally left empty.*
