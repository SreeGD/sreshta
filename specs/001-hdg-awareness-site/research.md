# Phase 0 Research: HDG Awareness Site

No items in the Technical Context were left as `NEEDS CLARIFICATION` — the three scope-defining
questions (quiz structure, certificate threshold, bilingual scope) were resolved with the user
before `spec.md` was written. This document records the rationale for the key technical choices
made in `plan.md`, and the alternatives considered.

## Decision: Pre-rendered static HTML pages, not a runtime-fetch single-page app

- **Decision**: Chapter, quiz, summary, and certificate pages are plain HTML files, generated once
  (at content-authoring time) from the JSON content files and checked into the repo. No page
  fetches chapter/quiz JSON at runtime to build its own DOM.
- **Rationale**: Satisfies the constitution's "chapter text remains readable without JavaScript"
  requirement directly — the text is already in the HTML. It also avoids a `file://` CORS problem
  (browsers block `fetch()` of local JSON when a page is opened directly from disk rather than via
  an HTTP server), which matters because camp organizers may want to double-click `index.html`
  locally before publishing it. It keeps the shipped site to literally flat files with zero
  client-side build step, matching Static-Site Simplicity.
- **Alternatives considered**: A single-page app that fetches `content/data/*/chapters.json` at
  runtime and renders views client-side. Rejected: breaks when opened from disk without a local
  server, and renders nothing for a visitor with JavaScript disabled or failing to load — violating
  the accessibility/graceful-degradation principle.

## Decision: CSS-only per-page language toggle, with JS only for cross-page memory

- **Decision**: Each generated page embeds both the English and Kannada text for its content, and a
  pair of hidden radio inputs plus `:checked` CSS selectors show only the selected language's text
  and hide the other, with no JavaScript required for the toggle to work on the page you're on. A
  small JS enhancement (`js/i18n.js`) reads/writes the chosen language to `localStorage` and
  pre-selects the right radio input on each new page load, so the choice carries across navigation
  for visitors who do have JavaScript.
- **Rationale**: Meets FR-002 and the accessibility principle (content readable and switchable with
  JS off) while still meeting FR-014 (persisted choice across navigation/reload) for the common case
  where JS is available. Avoids duplicate per-language page URLs, which would complicate the
  "switch without losing place" requirement.
- **Alternatives considered**: Separate `/en/` and `/kn/` page trees with a link to the translated
  URL. Rejected: a link-based switch does not "preserve progress" as naturally within quiz pages,
  and doubles the number of generated files without a corresponding benefit.

## Decision: Client-side-only certificate via the browser's print function

- **Decision**: The certificate is a styled HTML view (`certificate.html`), populated with the
  participant's name/date/score by `js/certificate.js`, with a `window.print()`-triggered
  "Download / Print" action and print-specific CSS (`@media print`) so the browser's own
  "Save as PDF" produces a clean certificate.
- **Rationale**: No backend exists to generate a PDF server-side, and the constitution forbids one.
  Every target browser already supports printing/saving a page as PDF, so this needs no third-party
  library, keeping the dependency count at zero.
- **Alternatives considered**: A client-side JS PDF-generation library (e.g., canvas-to-PDF).
  Rejected as unnecessary complexity/dependency weight for a feature the browser already provides.

## Decision: `sessionStorage` for quiz progress, `localStorage` for language preference

- **Decision**: Per-chapter quiz answers/scores live in `sessionStorage` (cleared when the browser
  tab/session ends); the selected language lives in `localStorage` (persists across sessions).
- **Rationale**: FR-015 requires that nothing is persisted outside the participant's own browser —
  both satisfy that. Quiz progress is treated as session-scoped per the "Edge Cases" resolution in
  `spec.md` (progress is not expected to carry over to a different browser/device, and a fresh visit
  reasonably starts fresh), while a remembered language choice is a convenience with no sensitivity
  and reasonably persists across visits.
- **Alternatives considered**: `localStorage` for everything (progress would silently persist across
  unrelated future visits, which could show a stale/confusing summary to a returning visitor months
  later); in-memory-only state (progress lost on any accidental reload, failing FR-014).

## Decision: Python for one-time content-extraction/page-generation tooling

- **Decision**: `scripts/*.py`, run manually by whoever maintains the content, not by visitors or at
  deploy time.
- **Rationale**: `pdftotext`/`pdfinfo` (poppler) are already available and already used to produce
  `content/raw/source-english.txt`; `python-docx` reads the Kannada `.docx` directly. Using one
  consistent, already-proven toolchain for both extraction and HTML generation is simpler than
  introducing a Node-based static site generator for a site with no other JS build needs.
- **Alternatives considered**: A Node-based static-site generator (e.g., Eleventy). Rejected as an
  extra toolchain/dependency for a site small enough (~13 chapters) not to need one, conflicting with
  Static-Site Simplicity.

**Output**: All technical choices resolved; proceeding to Phase 1 design.
