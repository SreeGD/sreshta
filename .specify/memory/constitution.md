# Srestha HDG Awareness Site Constitution
<!-- Static website raising awareness of His Divine Grace (HDG) A.C. Bhaktivedanta Swami
     Prabhupada, built from the SRESTHA_8-16_V12 camp book, with a chapter-based Q&A quiz
     and a certificate of completion. -->

## Core Principles

### I. Source Fidelity
All narrative, lesson, and quiz content MUST be derived from the provided SRESTHA_8-16_V12
materials (English PDF, Kannada PDF/DOCX) — never invented or substantively altered in
meaning. Paraphrasing for web readability is allowed; facts, quotes, Sanskrit verses, quiz
questions, and answer keys MUST match the source. Any gap or ambiguity in the source is
flagged rather than silently filled with invented content.

### II. Static-Site Simplicity
The site is plain, dependency-light HTML/CSS/JS that builds to static files and needs no
server, database, or runtime backend. No user accounts, no server-side state. All
interactivity (quiz logic, scoring, certificate generation) runs client-side so the site can
be hosted on any static host (GitHub Pages, Netlify, S3, etc.) or opened locally. Prefer the
simplest implementation that meets requirements; add a build tool or framework only when a
concrete requirement cannot be met without it.

### III. Accessible & Device-Agnostic
The primary audience is camp participants (age ~8-16) on shared or personal phones/tablets,
often on slow connections. The site MUST be responsive, readable (clear type, sufficient
contrast), keyboard- and touch-friendly, and functional on common mobile browsers without
requiring login, install, or payment. Pages should load quickly and degrade gracefully
without JavaScript where feasible (static content remains readable; only interactive quiz/
certificate features require JS).

### IV. Respectful, Devotional Tone (NON-NEGOTIABLE)
Srila Prabhupada is presented with the reverence appropriate to a revered spiritual teacher
throughout. Tone stays warm, educational, and encouraging — never satirical, trivializing, or
sensationalized. Quiz feedback for wrong answers is gentle and instructive, never mocking.
Honorifics ("Srila Prabhupada", "His Divine Grace") are used as in the source material.

### V. Verifiable, Honest Completion
A certificate of completion is issued only after a participant has genuinely engaged with the
quiz as defined in the feature spec (e.g., answered all questions, meeting a stated pass
threshold). The certificate records the participant's entered name, completion date, and a
score/summary consistent with their actual answers — never fabricated or granted by default.

## Content & Technology Constraints

- Content pipeline: source text is extracted once from the provided PDFs/DOCX into
  version-controlled content files (e.g., Markdown/JSON) under the project; the site is built
  from those extracted files, not from runtime PDF parsing.
- No tracking, ads, or third-party analytics beyond what the feature spec explicitly requires.
- No invented biographical facts, dates, or quotes beyond what the source book and its cited
  references (e.g., Encyclopedia Britannica quote) contain.
- English is the baseline language for v1; Kannada content from the provided materials MAY be
  added as a language option when explicitly scoped in a feature spec, not assumed by default.

## Development Workflow

- Follow the Spec Kit flow for all feature work: `/speckit-specify` → (optional
  `/speckit-clarify`) → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement`.
- Every feature spec and plan is checked against this constitution before implementation
  begins; conflicts are resolved by amending the spec/plan or proposing a constitution
  amendment, never by silently ignoring a principle.
- Keep the extracted content files and the live site in sync: a content correction is applied
  to the extracted content first, then propagated to any generated pages.

## Governance

This constitution supersedes ad-hoc practice for this project. Amendments are made via
`/speckit-constitution`, require a stated rationale, and bump the version per semantic
versioning (MAJOR: principle removed/redefined incompatibly; MINOR: principle or section
added; PATCH: wording/clarification only). All specs and plans are reviewed for compliance
with the principles above before `/speckit-implement` is run.

**Version**: 1.0.0 | **Ratified**: 2026-12-15 | **Last Amended**: 2026-12-15
