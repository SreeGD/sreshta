---
description: "Task list for the HDG Awareness Site feature"
---

# Tasks: HDG Awareness Site

**Status (2026-12-15): Implemented and live** at https://sreegd.github.io/sreshta/. Scope was amended
mid-implementation from bilingual (English/Kannada) to trilingual (English/Kannada/Telugu) — see the
amendment note in `spec.md` and the Constitution Check in `plan.md`. Implementation diverged from the
granular breakdown below in a few ways: content was authored directly into
`content/data/{en,kn,te}/*.json` rather than through intermediate `extract_kannada.py` /
`build_content_json.py` scripts (see `plan.md`'s "Deviation from the original plan"); Kannada
transcription was delegated to a background agent once a page-by-page `pdftotext -layout` pass found
a real text layer; and there is no separate Telugu-extraction task since Telugu has no source
document — it's a direct translation of the English/Kannada content. The individual checkboxes below
were not updated task-by-task after that pivot; treat this status note as authoritative over them.

**Input**: Design documents from `/specs/001-hdg-awareness-site/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/page-contracts.md, quickstart.md

**Tests**: Not explicitly requested in spec.md. In place of automated tests (there is no backend/API
to test against), this feature uses `scripts/validate_content.py` as an automated content-correctness
gate, plus the manual scenarios in `quickstart.md` as the acceptance check for each story.

**Organization**: Tasks are grouped by user story (from spec.md) so each can be built and verified
independently, in priority order (P1 → P2 → P3).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on an incomplete task)
- **[Story]**: Maps the task to US1/US2/US3 from spec.md
- File paths below are repo-root-relative, per plan.md's Project Structure

---

## Phase 1: Setup

**Purpose**: Project scaffolding, before any content or page logic exists.

- [ ] T001 Create the directory structure from plan.md's Project Structure: `chapters/`, `quizzes/`,
      `css/`, `js/`, `content/data/en/`, `content/data/kn/`, `scripts/` (`content/raw/` already exists
      with `source-english.txt`)
- [ ] T002 [P] Create `scripts/requirements.txt` listing `python-docx` (needed by the Kannada
      extraction script in Phase 2)
- [ ] T003 [P] Create `css/styles.css` with a mobile-first base reset and shared layout rules
      (`header`, `nav`, `main`, `footer`) per the constitution's Accessible & Device-Agnostic
      principle

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared tooling and markup every user story builds on.

**⚠️ CRITICAL**: No user story task may start until this phase is complete.

- [ ] T004 Write `scripts/extract_kannada.py`: use `python-docx` to extract the Kannada text from
      `SRESTHA_8-16_V12_Kannada.docx` (preferred over the PDF for Unicode fidelity), saving it to
      `content/raw/source-kannada.txt`
- [ ] T005 Run `python3 scripts/extract_kannada.py` to produce `content/raw/source-kannada.txt`
- [ ] T006 In `scripts/generate_pages.py`, implement the shared page-shell template (header with site
      title, the hidden `#lang-en`/`#lang-kn` radio pair with visible labels, `<nav>`, `<footer>`)
      used by every generated page, per contracts/page-contracts.md "Shared across all pages"
- [ ] T007 [P] Add the CSS-only language-toggle rules to `css/styles.css`: elements tagged
      `data-lang="kn"` hidden by default and shown when `#lang-kn:checked`, and the mirror rule for
      `data-lang="en"`, per contracts/page-contracts.md
- [ ] T008 [P] Write `js/i18n.js`: on page load, read `localStorage.getItem("hdg_lang")` and check the
      matching radio input if set; on every `change` event of `input[name="lang"]`, write the new
      value back to `localStorage`, per contracts/page-contracts.md and research.md's language-toggle
      decision
- [ ] T009 Write `scripts/validate_content.py` implementing every rule in data-model.md's "Content
      Validation Rules": unique `Chapter.id`/`QuizQuestion.id`; every `QuizQuestion.chapterId`
      references an existing chapter with `hasQuiz: true`; every `hasQuiz: true` chapter has at least
      one question and every `hasQuiz: false` chapter has none; every question's `options` has
      exactly the four keys `A`, `B`, `C`, `D` with no duplicates and `correctKey` matching one of
      them; hard-fail if `title.en`/`body.en` or any question's `prompt.en`/`options[].text.en` is
      missing or empty; warn (do not fail) if any `*.kn` field is missing or empty

**Checkpoint**: Shared shell, CSS-only toggle, language-memory script, and content validator are
ready — user story work can begin.

---

## Phase 3: User Story 1 - Learn about Srila Prabhupada's life (Priority: P1) 🎯 MVP

**Goal**: A visitor can read every chapter of the source book, in English or Kannada, with the
language toggle working even without JavaScript.

**Independent Test**: Open `index.html` (or serve it locally per quickstart.md), click through every
chapter via the Next links, and confirm every chapter from the source book appears in order with real
text; toggle languages on a few chapters without losing scroll position. No quiz or certificate code
is involved in this test.

- [ ] T010 [US1] Author `content/data/en/chapters.json`: transcribe all ~13 chapters' `id`, `order`,
      `title.en`, `body.en` (paragraphs plus any "LESSON"/"MAIN TEACHINGS" callouts), and `hasQuiz`
      flag from `content/raw/source-english.txt`, following the Chapter field table in data-model.md
      (`title.en` and `body.en` are required and must be non-empty)
- [ ] T011 [US1] Author `content/data/kn/chapters.json`: transcribe the same 13 chapters' `title.kn`/
      `body.kn` from `content/raw/source-kannada.txt` (T005), matching each entry's `id`/`order` to
      `content/data/en/chapters.json`
- [ ] T012 [US1] Run `python3 scripts/validate_content.py` against `content/data/{en,kn}/chapters.json`
      and resolve every hard failure (and ideally every warning) before continuing
- [ ] T013 [US1] Extend `scripts/generate_pages.py` to render `index.html` (chapter list/home page)
      and one `chapters/<id>.html` per `Chapter` record, embedding both `data-lang="en"` and
      `data-lang="kn"` title/body blocks and Previous/Next nav links ordered by `Chapter.order`, per
      contracts/page-contracts.md "Chapter page"
- [ ] T014 [US1] Run `python3 scripts/generate_pages.py` to produce `index.html` and `chapters/*.html`
- [ ] T015 [US1] Manually run quickstart.md Scenario 1 (read every chapter in order; toggle language
      on a few chapters) and the chapter-page half of Scenario 7 (disable JavaScript; confirm chapter
      text and the language toggle still work)

**Checkpoint**: User Story 1 is fully functional and independently testable — the site's core
awareness goal is met even before any quiz exists.

---

## Phase 4: User Story 2 - Test understanding with per-chapter Q&A (Priority: P2)

**Goal**: Every quiz-bearing chapter has a graded quiz immediately after it, and a final summary
combines all chapters' latest attempts into one score.

**Independent Test**: Complete every chapter quiz with a deliberate mix of correct/incorrect answers;
confirm per-question feedback appears and `summary.html` shows the correct combined total/percentage;
separately confirm visiting `summary.html` before finishing every quiz shows the "finish these
chapters" state instead of a score.

- [ ] T016 [US2] Author `content/data/en/quizzes.json`: transcribe every `QuizQuestion` (`id`,
      `chapterId`, `order`, `prompt.en`, four `options[].text.en` with keys `A`-`D`, `correctKey`)
      from the "MULTIPLE CHOICE QUESTIONS" blocks in `content/raw/source-english.txt`, following the
      QuizQuestion field table in data-model.md
- [ ] T017 [US2] Author `content/data/kn/quizzes.json`: transcribe the same questions' `prompt.kn`/
      `options[].text.kn` from `content/raw/source-kannada.txt`, matching each entry's `id` to
      `content/data/en/quizzes.json`
- [ ] T018 [US2] Run `python3 scripts/validate_content.py` against `content/data/{en,kn}/quizzes.json`
      and resolve every failure, in particular the "exactly four options with keys A/B/C/D and a
      matching `correctKey`" rule from data-model.md
- [ ] T019 [US2] Extend `scripts/generate_pages.py` to render one `quizzes/<chapterId>.html` per
      `hasQuiz: true` chapter: one `<fieldset data-question-id data-correct-key>` per question with
      its four labeled radio options (both languages `data-lang`-tagged) and a `#submit-quiz` button,
      per contracts/page-contracts.md "Quiz page"; update the Next link on a `hasQuiz` chapter's page
      to point at its quiz page before the following chapter
- [ ] T020 [P] [US2] Write `js/progress.js` implementing the `ChapterQuizAttempt` read/write contract
      against `sessionStorage` from data-model.md (keyed by `chapterId`; `answers` map; `correctCount`/
      `totalCount`/`completedAt`; a retake overwrites the prior attempt) and the `OverallResult`
      derivation rules (a chapter that is not yet completed is never counted as wrong;
      `passesThreshold` requires every quiz-bearing chapter completed AND `percentage >= 70`)
- [ ] T021 [US2] Write `js/quiz.js` per contracts/page-contracts.md's `js/quiz.js` contract: on
      `#submit-quiz` click, grade each fieldset's checked radio against its `data-correct-key`, show
      per-question correct/incorrect state, save the attempt via `js/progress.js`, then reveal the
      Continue link
- [ ] T022 [US2] Extend `scripts/generate_pages.py` to render `summary.html`'s static shell
      (`#summary-root`, and a `<script type="application/json" id="quiz-chapter-ids">` listing every
      `hasQuiz: true` chapter id), per contracts/page-contracts.md "Summary page"
- [ ] T023 [US2] Write `js/summary.js` per contracts/page-contracts.md's `js/summary.js` contract: read
      `#quiz-chapter-ids`, look up each chapter's attempt via `js/progress.js`, render the "finish
      these chapters first" state with links if any are missing, else render the combined score and
      either a certificate link (when `passesThreshold`) or retake links for every chapter (FR-007)
- [ ] T024 [US2] Run `python3 scripts/generate_pages.py` and manually run quickstart.md Scenario 2
      (per-chapter quizzes; switch language mid-quiz and confirm answers survive) and Scenario 3
      (incomplete run shows the unfinished-chapters state, not a score)

**Checkpoint**: User Stories 1 and 2 both work independently — reading plus quizzing-and-scoring is
complete, even before the certificate exists.

---

## Phase 5: User Story 3 - Earn and download a certificate of completion (Priority: P3)

**Goal**: A participant whose combined score is 70% or higher can enter their name and get a
printable certificate; below 70%, they are kept on the retry path instead.

**Independent Test**: Reach `summary.html` at or above 70%, follow the certificate link, confirm an
empty name is rejected and a valid name produces a certificate with the right name/date/score, and
that the print output shows only the certificate; separately, confirm visiting `certificate.html`
directly while below 70% redirects back to `summary.html`.

- [ ] T025 [US3] Extend `scripts/generate_pages.py` to render `certificate.html`'s static shell (a
      `#certificate-name` text input, a `#generate-certificate` button, and an empty
      `#certificate-root`), per contracts/page-contracts.md "Certificate page"
- [ ] T026 [US3] Write `js/certificate.js` per contracts/page-contracts.md's `js/certificate.js`
      contract: on load, re-derive `OverallResult` via `js/progress.js` and redirect to
      `summary.html` if `passesThreshold` is false; on `#generate-certificate` click, require a
      non-empty trimmed name (FR-008) and render the `Certificate` (name, today's date, score, current
      language) into `#certificate-root`; add a "Print / Save as PDF" button that calls
      `window.print()`
- [ ] T027 [P] [US3] Add `@media print` rules to `css/styles.css` that hide everything except
      `#certificate-root` when printing, per contracts/page-contracts.md
- [ ] T028 [US3] Run `python3 scripts/generate_pages.py` and manually run quickstart.md Scenario 4
      (below-threshold redirect and retake links) and Scenario 5 (above-threshold certificate
      generation, empty-name rejection, print output)

**Checkpoint**: All three user stories are independently functional — the feature is complete
end-to-end.

---

## Phase 6: Polish & Cross-Cutting Concerns

- [ ] T029 [P] Run quickstart.md Scenario 6 (360px-wide viewport) across `index.html`, one chapter
      page, one quiz page, `summary.html`, and `certificate.html`; fix any responsive issues found in
      `css/styles.css`
- [ ] T030 [P] Run the remaining half of quickstart.md Scenario 7 (JavaScript disabled) across a quiz
      page, `summary.html`, and `certificate.html` to confirm they degrade without visible errors,
      consistent with the constitution's Accessible & Device-Agnostic principle
- [ ] T031 Re-run `python3 scripts/validate_content.py` as a final pass and spot-check a sample of
      chapters/questions against the source PDFs for Source Fidelity and Respectful, Devotional Tone
      (constitution principles I and IV)
- [ ] T032 [P] Add a root `README.md` documenting how to run the site locally (quickstart.md), how to
      re-run the content scripts (T004-T009), and the project structure (plan.md)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately.
- **Foundational (Phase 2)**: Depends on Phase 1 — BLOCKS every user story.
- **User Story 1 (Phase 3)**: Depends only on Phase 2. No dependency on US2/US3.
- **User Story 2 (Phase 4)**: Depends on Phase 2; its generated pages link to US1's chapter pages, so
  build after US1, but its own content/scoring logic does not require US1's content to be *correct*,
  only present.
- **User Story 3 (Phase 5)**: Depends on Phase 2 and on US2's `js/progress.js`/`OverallResult` logic
  (T020) to know whether a participant qualifies.
- **Polish (Phase 6)**: Depends on all three user stories being complete.

### Within Each User Story

- Content authoring tasks (e.g., T010/T011, T016/T017) before the validator run for that content.
- Validator run before the generator task that consumes that content.
- Generator task before the manual quickstart verification for that story.

### Parallel Opportunities

- T002 and T003 (Setup) can run in parallel.
- T007 and T008 (Foundational) can run in parallel once T006 exists.
- T020 (`js/progress.js`) can be written in parallel with T019 (quiz page generation), since they
  touch different files; T021 (`js/quiz.js`) depends on both.
- T027 (print CSS) can run in parallel with T025/T026.
- T029, T030, and T032 (Polish) can all run in parallel.

---

## Parallel Example: Foundational Phase

```bash
Task: "Add CSS-only language-toggle rules to css/styles.css"
Task: "Write js/i18n.js for cross-page language memory"
```

## Parallel Example: User Story 2

```bash
Task: "Write js/progress.js implementing ChapterQuizAttempt/OverallResult per data-model.md"
Task: "Extend scripts/generate_pages.py to render quizzes/<chapterId>.html"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup) and Phase 2 (Foundational).
2. Complete Phase 3 (User Story 1).
3. **STOP and VALIDATE**: run quickstart.md Scenario 1 and the chapter half of Scenario 7.
4. At this point the awareness goal is already live and shareable, with no quiz/certificate yet.

### Incremental Delivery

1. Setup + Foundational → shared shell, toggle, and validator ready.
2. Add User Story 1 → verify independently → shareable as the awareness site (MVP).
3. Add User Story 2 → verify independently → quizzes and scoring live.
4. Add User Story 3 → verify independently → certificates live; feature complete.
5. Polish phase → mobile and no-JS checks, final content spot-check, README.

## Notes

- [P] tasks touch different files and have no unmet dependency within their phase.
- [US1]/[US2]/[US3] labels trace every user-story task back to spec.md's prioritized stories.
- Content-authoring tasks (chapters/quizzes JSON) are the most time-consuming steps in Phases 3-4;
  `scripts/validate_content.py` is the gate that catches structural mistakes early.
- No automated test framework is introduced; `scripts/validate_content.py` plus quickstart.md's
  manual scenarios serve as this feature's verification, matching its zero-backend scope.
