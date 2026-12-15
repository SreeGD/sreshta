# Phase 1 Data Model: HDG Awareness Site

All entities below are either **authored content** (checked into `content/data/*/*.json`, sourced
from the SRESTHA_8-16_V12 materials) or **runtime state** (held only in the visitor's browser, never
sent anywhere, per FR-015). None of this is served by an API — there is no backend.

## Authored content entities

### Chapter

| Field | Type | Notes |
|---|---|---|
| `id` | string (slug) | Stable identifier, e.g. `foundations-of-character`. Used as the quiz's `chapterId` and in filenames. |
| `order` | integer | 1-based reading position, matches the source book's table of contents. |
| `title.en`, `title.kn` | string | Chapter title in each language. `title.en` is required; `title.kn` may be a placeholder only during authoring (see Content Validation Rules). |
| `body.en`, `body.kn` | string[] | Paragraphs (and any "LESSON" / "MAIN TEACHINGS" callout blocks) in reading order, extracted verbatim/faithfully from the source. |
| `hasQuiz` | boolean | Whether this chapter has a `MULTIPLE CHOICE QUESTIONS` block in the source book. |

### QuizQuestion

| Field | Type | Notes |
|---|---|---|
| `id` | string (slug) | e.g. `foundations-of-character-q1`. |
| `chapterId` | string | FK to `Chapter.id`. Must be a chapter with `hasQuiz: true`. |
| `order` | integer | Position within that chapter's quiz. |
| `prompt.en`, `prompt.kn` | string | The question text. |
| `options` | array of 4 | `{ key: "A"\|"B"\|"C"\|"D", text: { en, kn } }`, in the order given in the source book. |
| `correctKey` | `"A"\|"B"\|"C"\|"D"` | Must match one of `options[].key`. |

**Relationship**: one `Chapter` (`hasQuiz: true`) → many `QuizQuestion` (its chapter's quiz, in `order`).

## Runtime state (browser-only, never persisted server-side)

### ChapterQuizAttempt — in `sessionStorage`, one entry per chapter

| Field | Type | Notes |
|---|---|---|
| `chapterId` | string | Key for this attempt. |
| `answers` | map `questionId -> selectedKey` | Only questions the visitor has answered so far. |
| `correctCount`, `totalCount` | integer | Computed once every question in the chapter has an answer. |
| `completedAt` | ISO timestamp | Set when the chapter's quiz is finished. |

**Retake rule**: starting a chapter's quiz again overwrites that chapter's entry — only the latest
attempt per chapter is kept (FR-006). "Completed" means every `QuizQuestion` for that `chapterId` has
an entry in `answers`.

### OverallResult — derived on demand, not stored separately

Computed by reading every `ChapterQuizAttempt` for every quiz-bearing chapter:

- `totalCorrect` = sum of `correctCount` across all completed attempts.
- `totalQuestions` = sum of `totalCount` across all quiz-bearing chapters (from authored content, not
  just completed ones — so a visitor can see how much is left).
- `percentage` = `totalCorrect / totalQuestions` across chapters that are completed; chapters not yet
  completed are **not** counted as answered-wrong, so an incomplete run is never shown as a final,
  low score. The summary page distinguishes "not all chapters completed yet" from "completed with a
  score below 70%" (see `quickstart.md` Scenario 3).
- `passesThreshold` = every quiz-bearing chapter is completed AND `percentage >= 70`.

### Certificate — rendered only, exists only in the DOM/printed output

| Field | Type | Notes |
|---|---|---|
| `participantName` | string | Required, non-empty after trimming whitespace (FR-008). |
| `completionDate` | string | Set to the current date at generation time. |
| `overallResult` | snapshot of `OverallResult` | Taken at the moment of generation. |
| `language` | `"en"\|"kn"` | Whichever language was active when the certificate was generated. |

## Content Validation Rules (enforced by `scripts/validate_content.py`)

- Every `Chapter.id` is unique; every `QuizQuestion.id` is unique.
- Every `QuizQuestion.chapterId` refers to an existing `Chapter` with `hasQuiz: true`.
- Every chapter with `hasQuiz: true` has at least one `QuizQuestion`; every chapter with
  `hasQuiz: false` has none (mirrors FR-004).
- Every `QuizQuestion.options` has exactly 4 entries with the keys `A`, `B`, `C`, `D` (no duplicates,
  none missing), and `correctKey` matches one of them.
- `title.en` and `body.en` are required for every chapter (hard failure if missing/empty); `prompt.en`
  and all four `options[].text.en` are required for every question. These are the hard failures.
- Missing/empty `*.kn` fields are a **warning**, not a hard failure — the generator falls back to the
  English text for that field (per the spec's edge case: incomplete Kannada shows English rather than
  blank/broken layout), but the warning must be resolved before a chapter is considered
  translation-complete.

## Note on quiz-answer visibility (accepted limitation)

Because there is no backend, the correct answer for each question necessarily exists somewhere in
the page's own HTML/JS for `quiz.js` to grade against — a visitor who inspects page source before
answering could find it. This is an accepted limitation for an awareness/outreach quiz (not a
proctored exam), consistent with the constitution's scope (no security/anti-cheating requirement was
stated). No obfuscation is added for this, to avoid unjustified complexity.
