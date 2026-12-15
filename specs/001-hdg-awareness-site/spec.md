# Feature Specification: HDG Awareness Site

**Feature Branch**: `001-hdg-awareness-site`

**Created**: 2026-12-15

**Status**: Draft

**Input**: User description: "Build a static website that creates awareness of His Divine Grace (HDG) A.C. Bhaktivedanta Swami Prabhupada ('Srila Prabhupada'), based on the SRESTHA_8-16_V12 camp book (ISKCON ABIDS, Hyderabad), with chapter content, per-chapter Q&A quizzes, a final combined score with a 70% passing threshold, a downloadable certificate of completion, and a trilingual English/Kannada/Telugu toggle."

**Amendment (2026-12-15)**: Scope expanded from bilingual (English/Kannada) to trilingual (English/Kannada/Telugu) at the user's request. Telugu content is a translation produced directly by the implementer (no separate Telugu source document was supplied), reviewed for fidelity to the English/Kannada meaning rather than extracted from a fourth source file.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Learn about Srila Prabhupada's life (Priority: P1)

A visitor (camp participant, family member, or anyone curious) opens the site and reads through the chapters of Srila Prabhupada's life story — his early life, mentorship, courage, leadership, teachings, and legacy — exactly as told in the SRESTHA camp book, in the language of their choice (English, Kannada, or Telugu).

**Why this priority**: This is the core awareness goal of the site. Even a visitor who never takes a quiz should come away understanding who Srila Prabhupada was and why his life matters. Without this, there is no site.

**Independent Test**: Can be fully tested by opening the site fresh, browsing every chapter in all three languages, and confirming the story reads coherently start to finish — delivers value with zero other features built.

**Acceptance Scenarios**:

1. **Given** a visitor lands on the home page, **When** they browse the list of chapters, **Then** they see every chapter from the source book in reading order with a short preview or title.
2. **Given** a visitor is reading a chapter in English, **When** they switch the language toggle to Kannada or Telugu, **Then** the same chapter's content re-renders in that language without losing their place in the chapter list.
3. **Given** a visitor reads a chapter, **When** they reach the end of it, **Then** they can continue to the next chapter (or its quiz, per User Story 2) without hunting for navigation.

---

### User Story 2 - Test understanding with per-chapter Q&A (Priority: P2)

After reading a chapter that has quiz questions in the source book, a participant answers that chapter's multiple-choice questions immediately, gets clear feedback, and proceeds chapter by chapter until a final summary shows their combined result across all chapters.

**Why this priority**: Turns passive reading into active engagement and is the direct prerequisite for the certificate. It depends on Story 1's content existing but is independently demonstrable once a couple of chapters have quizzes wired up.

**Independent Test**: Can be fully tested by completing every per-chapter quiz with a mix of correct/incorrect answers and confirming the final summary shows the correct combined total and percentage.

**Acceptance Scenarios**:

1. **Given** a participant finishes reading a chapter that has quiz questions, **When** they start that chapter's quiz, **Then** they see that chapter's multiple-choice questions one at a time or as a list, each with exactly the options from the source book.
2. **Given** a participant selects an answer for a question, **When** they submit it, **Then** they see whether it was correct, in an encouraging, non-mocking way, before moving to the next question.
3. **Given** a participant has completed every chapter's quiz, **When** they reach the end, **Then** they see a final summary screen with total correct answers, total questions, and an overall percentage across all chapters.
4. **Given** a participant switches language mid-quiz, **When** the page re-renders in the new language, **Then** their already-given answers and progress are preserved.
5. **Given** a chapter has no quiz questions in the source book, **When** a participant reaches that chapter, **Then** they are not shown an empty or broken quiz step for it.

---

### User Story 3 - Earn and download a certificate of completion (Priority: P3)

A participant who reaches the final summary with a combined score of at least 70% enters their name and receives a certificate of completion they can download or print, showing their name, the completion date, and their score.

**Why this priority**: This is the payoff/incentive for engaging with the content and quizzes, and depends on Stories 1 and 2 being complete. It is the smallest independently testable slice, built last.

**Independent Test**: Can be fully tested by reaching the final summary with a score at or above 70%, entering a name, and confirming a certificate renders with the correct name, today's date, and score, and can be downloaded or printed; and separately, confirming a score below 70% does not offer a certificate but does offer a retry path.

**Acceptance Scenarios**:

1. **Given** a participant's combined score is 70% or higher, **When** they reach the final summary, **Then** they are prompted to enter their name to generate a certificate.
2. **Given** a participant enters their name and confirms, **When** the certificate is generated, **Then** it displays their entered name, the current date, and their overall score, in the language they were last viewing the site in.
3. **Given** a participant tries to generate a certificate with an empty name, **When** they submit, **Then** they are asked to enter a name before the certificate is produced.
4. **Given** a participant's combined score is below 70%, **When** they reach the final summary, **Then** they see their score, an explanation that 70% is needed, and a clear way to retake the chapter quizzes they want to improve.
5. **Given** a participant has a certificate on screen, **When** they choose to download or print it, **Then** they get a copy suitable for saving or printing without needing any account or server round-trip.

---

### Edge Cases

- What happens if a participant retakes a chapter's quiz after already completing it? Only their latest attempt for that chapter counts toward the combined score.
- What happens if a participant closes or refreshes the browser mid-quiz? Their progress for the current session should survive a reload of the same browser/device; progress is not expected to carry over to a different browser or device.
- What happens if Kannada or Telugu content for a specific chapter or question is missing or incomplete at launch? That chapter/question still displays in English with no broken layout, rather than showing blank or error text.
- What happens if a participant's name contains unusual characters, is very long, or is in Kannada or Telugu script? The certificate still renders legibly, wrapping or scaling the name rather than cutting it off or breaking the layout.
- What happens on a very narrow phone screen or with the device font size increased for accessibility? Chapter text, quiz questions, and the certificate all remain readable without horizontal scrolling or overlapping elements.
- What happens if a visitor jumps directly to the quiz for a chapter without reading that chapter first? They are still able to take the quiz; reading is encouraged but not gated/enforced.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The site MUST present every chapter/section from the SRESTHA_8-16_V12 source book as readable content, faithful to the source text, in reading order.
- **FR-002**: The site MUST offer a language toggle between English, Kannada, and Telugu that is available from any page and re-renders the current chapter/quiz/summary content in the newly selected language.
- **FR-003**: For every chapter that contains multiple-choice questions in the source book, the site MUST present that chapter's full set of questions, each with exactly the answer options given in the source book, as a quiz tied to that chapter.
- **FR-004**: For a chapter with no quiz questions in the source book, the site MUST NOT present a quiz step for that chapter.
- **FR-005**: The site MUST score each chapter quiz (correct vs. total for that chapter) and combine all chapter scores into one overall total, correct count, and percentage shown on a final summary screen reached only after all chapter quizzes are addressed.
- **FR-006**: The site MUST let a participant retake any chapter's quiz, and MUST use only the latest attempt per chapter when computing the combined score.
- **FR-007**: The site MUST offer a certificate-generation step only when the combined score is 70% or greater; below that threshold it MUST show the score and a way to retry instead of offering a certificate.
- **FR-008**: The site MUST require a non-empty participant name before generating a certificate.
- **FR-009**: A generated certificate MUST display the participant's entered name, the completion date, and their overall score/percentage.
- **FR-010**: The site MUST let a participant download or print their certificate using only the browser (no account, login, or server submission).
- **FR-011**: The site MUST function fully (reading, quizzes, scoring, certificate) without any server-side processing — all quiz scoring, language switching, and certificate rendering happen in the participant's own browser.
- **FR-012**: The site MUST remain usable on common mobile phone screen sizes without horizontal scrolling or illegible text.
- **FR-013**: The site MUST NOT fabricate or alter the meaning of any biographical fact, quote, verse, question, or answer relative to the SRESTHA_8-16_V12 source materials (English and Kannada); Telugu content, having no separate source document, MUST preserve the same meaning as the English/Kannada materials rather than introducing new claims.
- **FR-014**: The site MUST preserve a participant's in-progress quiz answers across a language switch and across a reload of the same browser session.
- **FR-015**: The site MUST NOT collect, transmit, or store participant names, scores, or answers outside the participant's own browser/device.

### Key Entities

- **Chapter**: A section of the source book (e.g., "Foundations of Character"); has a title, an order/position in the book, body content in English, Kannada, and Telugu, and a flag for whether it has an associated quiz.
- **Quiz Question**: Belongs to one chapter; has a prompt, four answer options, and the correct option, in English, Kannada, and Telugu.
- **Chapter Quiz Attempt**: A participant's answers and resulting score for one chapter's quiz within the current session; superseded by a later attempt for the same chapter.
- **Overall Result**: The combined total questions, total correct, and percentage across all chapters' latest attempts, plus whether it meets the 70% certificate threshold.
- **Certificate**: The participant's entered name, the completion date, and the overall result, rendered for download/printing; exists only transiently in the browser, not persisted anywhere else.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A first-time visitor can read every chapter of Srila Prabhupada's story and reach the final quiz summary screen using only the site itself, with no outside instructions needed.
- **SC-002**: 100% of chapter content, quiz questions, answer options, and correct answers shown on the site match the SRESTHA_8-16_V12 source book in the corresponding language.
- **SC-003**: A participant with a combined score of 70% or higher can go from the final summary screen to a downloaded or printed certificate in under one minute, entering only their name.
- **SC-004**: The site is fully readable and operable (chapters, quizzes, certificate) on a phone screen as narrow as 360px wide, with no horizontal scrolling.
- **SC-005**: Switching between English, Kannada, and Telugu at any point during reading or quizzes preserves all progress 100% of the time (no answers or position lost).
- **SC-006**: A participant scoring below 70% always sees their exact score and a working path to retake chapter quizzes, with no dead end.

## Assumptions

- Kannada chapter and quiz content is derived from the provided SRESTHA_8-16_V12_Kannada PDF/DOCX; where machine extraction from those files is unreliable, the Kannada text is corrected by hand before publishing rather than shipped with extraction errors. Telugu has no separate source document; its content is a direct translation of the English/Kannada material, produced by the implementer rather than extracted from a fourth source file.
- "HDG" is understood by site visitors as shorthand for "His Divine Grace," the honorific used for Srila Prabhupada in the source book; the site spells this out on first use for visitors unfamiliar with the term.
- The certificate is rendered as styled content in the browser (e.g., printable via the browser's own print/"save as PDF" function); no server-side document generation is used, consistent with the static, backend-less nature of the site.
- Quiz progress, scores, and certificates are session-local to one browser/device; a participant who switches devices starts over, and no mechanism is provided for camp organizers to collect or verify certificates centrally.
- Based on the source book, 12 of the 13 chapters/sections contain a multiple-choice quiz block (59 questions total, after excluding one question the printed book itself left without answer options); only the Introduction is reading-only, per FR-004.
- "Retry" for a below-threshold score means retaking one or more chapter quizzes and recomputing the combined score from the latest attempts (FR-006), not a full site reset.
