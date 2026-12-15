#!/usr/bin/env python3
"""Validates content/data/<lang>/{chapters,quizzes}.json against the content rules in data-model.md."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ["en", "kn", "te"]
OPTION_KEYS = {"A", "B", "C", "D"}

errors = []
warnings = []


def load(lang, name):
    path = ROOT / "content" / "data" / lang / f"{name}.json"
    if not path.exists():
        errors.append(f"{path}: missing file")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        errors.append(f"{path}: invalid JSON ({e})")
        return None


def main():
    data = {lang: {"chapters": load(lang, "chapters"), "quizzes": load(lang, "quizzes")} for lang in LANGS}

    if data["en"]["chapters"] is None or data["en"]["quizzes"] is None:
        print("\n".join(errors))
        sys.exit(1)

    en_chapters = data["en"]["chapters"]
    en_quizzes = data["en"]["quizzes"]
    en_chapter_ids = [c["id"] for c in en_chapters]
    en_question_ids = [q["id"] for q in en_quizzes]

    if len(en_chapter_ids) != len(set(en_chapter_ids)):
        errors.append("en/chapters.json: duplicate chapter id")
    if len(en_question_ids) != len(set(en_question_ids)):
        errors.append("en/quizzes.json: duplicate question id")

    chapter_has_quiz = {c["id"]: c["hasQuiz"] for c in en_chapters}
    chapter_ids_set = set(en_chapter_ids)

    questions_per_chapter = {}
    for q in en_quizzes:
        questions_per_chapter.setdefault(q["chapterId"], []).append(q)
        if q["chapterId"] not in chapter_ids_set:
            errors.append(f"en/quizzes.json: question {q['id']} references unknown chapterId {q['chapterId']}")
        elif not chapter_has_quiz.get(q["chapterId"]):
            errors.append(f"en/quizzes.json: question {q['id']} belongs to chapter {q['chapterId']} which has hasQuiz=false")

    for cid, has_quiz in chapter_has_quiz.items():
        count = len(questions_per_chapter.get(cid, []))
        if has_quiz and count == 0:
            errors.append(f"chapter {cid}: hasQuiz=true but has no questions")
        if not has_quiz and count > 0:
            errors.append(f"chapter {cid}: hasQuiz=false but has {count} questions")

    for q in en_quizzes:
        keys = sorted(o["key"] for o in q.get("options", []))
        if keys != sorted(OPTION_KEYS):
            errors.append(f"en/quizzes.json: question {q['id']} options keys {keys} != A/B/C/D")
        if q.get("correctKey") not in OPTION_KEYS:
            errors.append(f"en/quizzes.json: question {q['id']} correctKey {q.get('correctKey')!r} invalid")
        if not q.get("prompt", "").strip():
            errors.append(f"en/quizzes.json: question {q['id']} missing prompt")
        for o in q.get("options", []):
            if not o.get("text", "").strip():
                errors.append(f"en/quizzes.json: question {q['id']} option {o.get('key')} missing text")

    for c in en_chapters:
        if not c.get("title", "").strip():
            errors.append(f"en/chapters.json: chapter {c['id']} missing title")
        if not c.get("body"):
            errors.append(f"en/chapters.json: chapter {c['id']} missing body")

    # Cross-language checks: kn/te must have the same chapter and question ids as en.
    for lang in ["kn", "te"]:
        chapters = data[lang]["chapters"]
        quizzes = data[lang]["quizzes"]
        if chapters is None or quizzes is None:
            continue

        lang_chapter_ids = {c["id"] for c in chapters}
        if lang_chapter_ids != chapter_ids_set:
            missing = chapter_ids_set - lang_chapter_ids
            extra = lang_chapter_ids - chapter_ids_set
            if missing:
                errors.append(f"{lang}/chapters.json: missing chapter ids {sorted(missing)}")
            if extra:
                errors.append(f"{lang}/chapters.json: unexpected chapter ids {sorted(extra)}")

        lang_question_ids = {q["id"] for q in quizzes}
        en_question_id_set = set(en_question_ids)
        if lang_question_ids != en_question_id_set:
            missing = en_question_id_set - lang_question_ids
            extra = lang_question_ids - en_question_id_set
            if missing:
                errors.append(f"{lang}/quizzes.json: missing question ids {sorted(missing)}")
            if extra:
                errors.append(f"{lang}/quizzes.json: unexpected question ids {sorted(extra)}")

        for q in quizzes:
            keys = sorted(o["key"] for o in q.get("options", []))
            if keys != sorted(OPTION_KEYS):
                errors.append(f"{lang}/quizzes.json: question {q['id']} options keys {keys} != A/B/C/D")
            if q.get("correctKey") not in OPTION_KEYS:
                errors.append(f"{lang}/quizzes.json: question {q['id']} correctKey invalid")
            if not q.get("prompt", "").strip():
                warnings.append(f"{lang}/quizzes.json: question {q['id']} missing prompt (will fall back to English)")
            for o in q.get("options", []):
                if not o.get("text", "").strip():
                    warnings.append(f"{lang}/quizzes.json: question {q['id']} option {o.get('key')} missing text (will fall back to English)")

        for c in chapters:
            if not c.get("title", "").strip():
                warnings.append(f"{lang}/chapters.json: chapter {c['id']} missing title (will fall back to English)")
            if not c.get("body"):
                warnings.append(f"{lang}/chapters.json: chapter {c['id']} missing body (will fall back to English)")

    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print("Errors:")
        for e in errors:
            print(f"  - {e}")
        print(f"\n{len(errors)} error(s), {len(warnings)} warning(s).")
        sys.exit(1)

    print(f"OK: {len(en_chapters)} chapters, {len(en_quizzes)} questions, {len(LANGS)} languages. {len(warnings)} warning(s).")


if __name__ == "__main__":
    main()
