# Quickstart: HDG Awareness Site

## Prerequisites

- Content has been extracted/authored into `content/data/en/{chapters,quizzes}.json` and
  `content/data/kn/{chapters,quizzes}.json`, validated with `python3 scripts/validate_content.py`.
- Static pages have been generated with `python3 scripts/generate_pages.py` (produces/updates
  `index.html`, `chapters/*.html`, `quizzes/*.html`).

## Run it locally

Because the pages are plain static files, any static server works; from the repo root:

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000/` in a browser. (Opening `index.html` directly via `file://` also
works for this feature, since content is pre-rendered into the HTML rather than fetched at runtime —
see `research.md`.)

## Validation scenarios

Each scenario below maps to the acceptance scenarios in `spec.md`; run through all of them before
calling the feature done.

1. **Read the story (User Story 1)** — Open `index.html`, click through every chapter in order via
   the Next links. Confirm every chapter from the source book appears, in order, with real text (not
   placeholders). Toggle the language radio on a couple of chapters and confirm the Kannada text
   appears in place without navigating away or losing scroll position.

2. **Take the quizzes (User Story 2)** — From a chapter with a quiz, continue to its quiz page,
   answer all questions (mix of correct/incorrect on purpose), submit, and confirm per-question
   correct/incorrect feedback appears before you continue. Repeat for every quiz-bearing chapter,
   then confirm `summary.html` shows a combined total/percentage matching what you'd expect from your
   answers. Switch language mid-quiz and confirm your already-given answers are still selected.

3. **Incomplete run** — Visit `summary.html` directly (or via the nav) before finishing every chapter
   quiz. Confirm it tells you which chapters are unfinished and links to them, rather than showing a
   final score.

4. **Below-threshold path (User Story 3, negative)** — Deliberately answer enough questions wrong to
   score under 70% combined, reach `summary.html`, and confirm you see your exact score, the 70%
   requirement, and working "retake" links — and that `certificate.html` (if visited directly)
   redirects back to `summary.html` rather than letting you generate a certificate.

5. **Above-threshold path (User Story 3, positive)** — Retake chapter quizzes until your combined
   score is 70% or higher, reach `summary.html`, follow the certificate link, try submitting an empty
   name (should be rejected), then enter a name and confirm the rendered certificate shows that name,
   today's date, and your score. Use the Print/Save-as-PDF action and confirm the printed output
   shows only the certificate.

6. **Mobile check** — Resize the browser (or use device emulation) to a 360px-wide viewport and repeat
   scenario 1 and the certificate view from scenario 5; confirm no horizontal scrolling and all text
   stays legible.

7. **No-JS check** — Disable JavaScript and open a chapter page. Confirm the chapter text is still
   fully readable and the language toggle still switches text on that page (pure CSS); quiz/summary/
   certificate pages are expected to be non-functional without JS, per the constitution.
