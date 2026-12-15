# Phase 1 Contracts: Page/DOM Contracts

There is no network API in this feature (no backend). The "contracts" here are the interfaces
between the content-generation script (`scripts/generate_pages.py`, the producer) and the
hand-written JS modules (`js/*.js`, the consumers) — i.e., the DOM structure and data attributes each
generated page must provide so the JS can find and drive it. Treat this as the thing both the
generator and the JS must agree on; breaking either side without the other is the "contract break"
to watch for during implementation.

## Shared across all pages

- `<html lang="en">` by default; a pair of hidden radio inputs in the page `<header>`:
  `<input type="radio" name="lang" id="lang-en" value="en" checked>` /
  `id="lang-kn" value="kn"`, with visible `<label>`s acting as the toggle buttons. CSS rules keyed off
  `#lang-en:checked ~ ... [data-lang="kn"]` (and the mirror for `kn`) show/hide same-content blocks
  marked `data-lang="en"` / `data-lang="kn"`. This is what makes the toggle work with JS disabled.
- `js/i18n.js` runs on every page: on load, reads `localStorage.getItem("hdg_lang")` and, if set,
  checks the matching radio input (so the CSS rule above applies immediately); on every `change`
  event on `input[name="lang"]`, writes the new value back to `localStorage`.
- A `<nav>` with "Previous / Next" links (chapter → its quiz if `hasQuiz`, else next chapter; last
  chapter/quiz → `summary.html`), generated from `Chapter.order`.

## Chapter page (`chapters/<id>.html`)

- Generated from one `Chapter` record. `title.en`/`title.kn` render in an `<h1>` (two copies, each
  tagged `data-lang`). `body.en`/`body.kn` paragraphs render inside `<article data-lang="en">` /
  `<article data-lang="kn">`.
- Needs no page-specific JS — it is static text plus the shared language-toggle CSS/JS.

## Quiz page (`quizzes/<chapterId>.html`)

- Only generated for chapters with `hasQuiz: true`.
- Each `QuizQuestion` renders as a `<fieldset data-question-id="...">` containing the prompt (both
  languages, `data-lang`-tagged) and four `<label><input type="radio" name="q-<questionId>"
  value="A|B|C|D">...</label>` options (option text both-languages tagged the same way).
- The fieldset also carries `data-correct-key="A|B|C|D"` (see data-model.md's accepted-limitation
  note on visibility) for `js/quiz.js` to grade against — not rendered as visible text.
- A "Submit chapter quiz" button with `id="submit-quiz"`.
- `js/quiz.js` contract: on `#submit-quiz` click, for every `fieldset[data-question-id]` read the
  checked radio's `value`, compare to `data-correct-key`, show per-question correct/incorrect state,
  write a `ChapterQuizAttempt` (see data-model.md) to `sessionStorage` keyed by `chapterId`, then
  reveal the "Continue" link (to the next chapter/quiz or `summary.html`).

## Summary page (`summary.html`)

- Static shell with an empty `<section id="summary-root">` — entirely filled in by `js/summary.js`,
  since the result depends on `sessionStorage` content that doesn't exist until the visitor reaches
  this page.
- `js/summary.js` contract: read every quiz-bearing chapter's id (embedded in the page as a JSON
  array, `<script type="application/json" id="quiz-chapter-ids">`) and look up each one's
  `ChapterQuizAttempt` in `sessionStorage`.
  - If any listed chapter has no completed attempt: render the "finish these chapters first" state
    with links to the missing chapter quizzes. No score is shown as final in this state.
  - Else: compute `OverallResult` and render the score. If `passesThreshold`, render a "Get your
    certificate" link to `certificate.html`; else render the score plus "Retake a chapter quiz" links
    for every chapter, per FR-007.

## Certificate page (`certificate.html`)

- Static shell: a name `<input id="certificate-name">`, a "Generate" button `id="generate-certificate"`,
  and an empty `<section id="certificate-root">`.
- `js/certificate.js` contract: on load, re-derive `OverallResult` from `sessionStorage` exactly as
  `summary.js` does; if `passesThreshold` is false, redirect back to `summary.html` (a participant
  should not be able to reach this page directly without qualifying). On "Generate" click, require a
  non-empty trimmed name (FR-008); render the `Certificate` (name, today's date, score, current
  language) into `#certificate-root` using a print-friendly layout, and reveal a "Print / Save as PDF"
  button that calls `window.print()`. `@media print` CSS hides everything except `#certificate-root`.
