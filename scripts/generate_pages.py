#!/usr/bin/env python3
"""Generates index.html, chapters/*.html, quizzes/*.html, summary.html, certificate.html
and js/generated-quiz-meta.js from content/data/<lang>/{chapters,quizzes}.json.

Run after editing content: python3 scripts/generate_pages.py
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ["en", "kn", "te"]
LANG_LABELS = {"en": "English", "kn": "ಕನ್ನಡ", "te": "తెలుగు"}
SITE_TITLE = {
    "en": "His Divine Grace — Srila Prabhupada",
    "kn": "ಶ್ರೀಲ ಪ್ರಭುಪಾದರು",
    "te": "శ్రీల ప్రభుపాదులు",
}


def load(lang, name):
    path = ROOT / "content" / "data" / lang / f"{name}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def esc(s):
    return html.escape(s, quote=True)


def by_id(lang_data, key="id"):
    return {item[key]: item for item in lang_data} if lang_data else {}


def get_field(records_by_lang, item_id, field, fallback_lang="en"):
    """Returns {lang: value}, falling back to English text when a language is missing/empty."""
    out = {}
    fallback = records_by_lang.get(fallback_lang, {}).get(item_id, {}).get(field)
    for lang in LANGS:
        rec = records_by_lang.get(lang, {}).get(item_id)
        val = rec.get(field) if rec else None
        if not val:
            val = fallback
        out[lang] = val
    return out


def lang_toggle_html():
    labels = "\n".join(
        f'      <label for="lang-{l}" class="lang-label">{esc(LANG_LABELS[l])}</label>'
        for l in LANGS
    )
    inputs = "\n".join(
        f'    <input type="radio" name="lang" id="lang-{l}" value="{l}"'
        + (" checked" if l == "en" else "")
        + ">"
        for l in LANGS
    )
    return f"""{inputs}
    <div class="lang-toggle" role="group" aria-label="Language / ಭಾಷೆ / భాష">
{labels}
    </div>"""


def multi_lang_block(tag, values, css_class=""):
    cls = f' class="{css_class}"' if css_class else ""
    parts = []
    for l in LANGS:
        parts.append(f'<{tag}{cls} data-lang="{l}">{values[l]}</{tag}>')
    return "\n".join(parts)


def page_shell(title_by_lang, body_html, css_rel="css/styles.css", js_rel="js", home_rel="index.html", extra_head="", body_attrs=""):
    title = " / ".join(title_by_lang[l] for l in LANGS)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<link rel="stylesheet" href="{css_rel}">
{extra_head}</head>
<body{body_attrs}>
{lang_toggle_html()}
<header class="site-header">
  <a class="site-title" href="{home_rel}">
{multi_lang_block("span", {l: esc(SITE_TITLE[l]) for l in LANGS})}
  </a>
</header>
<main>
{body_html}
</main>
<footer class="site-footer">
{multi_lang_block("p", {
    "en": "SRESTHA &middot; ISKCON ABIDS, Hyderabad",
    "kn": "SRESTHA &middot; ಇಸ್ಕಾನ್ ಆಬಿಡ್ಸ್, ಹೈದರಾಬಾದ್",
    "te": "SRESTHA &middot; ఇస్కాన్ ఆబిడ్స్, హైదరాబాద్",
})}
</footer>
<script src="{js_rel}/i18n.js"></script>
</body>
</html>
"""


def render_paragraphs(paragraphs_by_lang):
    out = []
    n = len(paragraphs_by_lang["en"])
    for i in range(n):
        vals = {l: esc(paragraphs_by_lang[l][i]) if i < len(paragraphs_by_lang[l]) else esc(paragraphs_by_lang["en"][i]) for l in LANGS}
        out.append(multi_lang_block("p", vals))
    return "\n".join(out)


def nav_links(prev_href, prev_label, next_href, next_label):
    def side(href, label_by_lang, cls):
        if not href:
            return ""
        return f'<a class="{cls}" href="{esc(href)}">{multi_lang_block("span", {l: esc(label_by_lang[l]) for l in LANGS})}</a>'

    prev_html = side(prev_href, prev_label, "nav-prev") if prev_href else '<span></span>'
    next_html = side(next_href, next_label, "nav-next") if next_href else '<span></span>'
    return f'<nav class="page-nav">{prev_html}{next_html}</nav>'


LABELS = {
    "next_chapter": {"en": "Next chapter →", "kn": "ಮುಂದಿನ ಅಧ್ಯಾಯ →", "te": "తదుపరి అధ్యాయం →"},
    "prev_chapter": {"en": "← Previous", "kn": "← ಹಿಂದಕ್ಕೆ", "te": "← వెనుకకు"},
    "take_quiz": {"en": "Take this chapter's quiz →", "kn": "ಈ ಅಧ್ಯಾಯದ ಕ್ವಿಜ್ ತೆಗೆದುಕೊಳ್ಳಿ →", "te": "ఈ అధ్యాయం క్విజ్ తీసుకోండి →"},
    "back_to_chapter": {"en": "← Back to chapter", "kn": "← ಅಧ್ಯಾಯಕ್ಕೆ ಹಿಂತಿರುಗಿ", "te": "← అధ్యాయానికి తిరిగి వెళ్ళండి"},
    "continue": {"en": "Continue →", "kn": "ಮುಂದುವರಿಸಿ →", "te": "కొనసాగించండి →"},
    "home": {"en": "← Home", "kn": "← ಮುಖಪುಟ", "te": "← హోమ్"},
    "to_summary": {"en": "See your results →", "kn": "ನಿಮ್ಮ ಫಲಿತಾಂಶ ನೋಡಿ →", "te": "మీ ఫలితాలు చూడండి →"},
    "submit": {"en": "Submit answers", "kn": "ಉತ್ತರಗಳನ್ನು ಸಲ್ಲಿಸಿ", "te": "సమాధానాలు సమర్పించండి"},
    "answer_all": {
        "en": "Please answer every question before submitting.",
        "kn": "ಸಲ್ಲಿಸುವ ಮೊದಲು ಪ್ರತಿ ಪ್ರಶ್ನೆಗೂ ಉತ್ತರಿಸಿ.",
        "te": "సమర్పించే ముందు ప్రతి ప్రశ్నకు సమాధానం ఇవ్వండి.",
    },
    "score_label": {"en": "Your score for this chapter:", "kn": "ಈ ಅಧ್ಯಾಯದ ನಿಮ್ಮ ಅಂಕಗಳು:", "te": "ఈ అధ్యాయంలో మీ స్కోరు:"},
}


def build_chapters(chapters_data, quizzes_data):
    chapters_by_lang = {l: by_id(chapters_data[l]) for l in LANGS}
    quizzes_by_lang = {l: by_id(quizzes_data[l]) for l in LANGS}
    en_chapters = sorted(chapters_data["en"], key=lambda c: c["order"])

    questions_per_chapter = {}
    for q in quizzes_data["en"]:
        questions_per_chapter.setdefault(q["chapterId"], []).append(q)
    for cid in questions_per_chapter:
        questions_per_chapter[cid].sort(key=lambda q: q["order"])

    chapters_dir = ROOT / "chapters"
    quizzes_dir = ROOT / "quizzes"
    chapters_dir.mkdir(exist_ok=True)
    quizzes_dir.mkdir(exist_ok=True)

    quiz_meta = []

    for i, ch in enumerate(en_chapters):
        cid = ch["id"]
        title_vals = get_field(chapters_by_lang, cid, "title")
        body_vals = {l: chapters_by_lang[l].get(cid, {}).get("body") or chapters_by_lang["en"][cid]["body"] for l in LANGS}
        has_quiz = ch["hasQuiz"]

        prev_ch = en_chapters[i - 1] if i > 0 else None
        next_ch = en_chapters[i + 1] if i + 1 < len(en_chapters) else None

        if has_quiz:
            next_href, next_label = f"../quizzes/{cid}.html", LABELS["take_quiz"]
        elif next_ch:
            next_href, next_label = f"{next_ch['id']}.html", LABELS["next_chapter"]
        else:
            next_href, next_label = "../summary.html", LABELS["to_summary"]

        if prev_ch:
            prev_href, prev_label = f"{prev_ch['id']}.html", LABELS["prev_chapter"]
        else:
            prev_href, prev_label = "../index.html", LABELS["home"]

        body = f"""<article class="chapter">
  <h1>{multi_lang_block("span", {l: esc(title_vals[l]) for l in LANGS})}</h1>
{render_paragraphs(body_vals)}
</article>
{nav_links(prev_href, prev_label, next_href, next_label)}"""

        html_doc = page_shell(title_vals, body, css_rel="../css/styles.css", js_rel="../js", home_rel="../index.html")
        (chapters_dir / f"{cid}.html").write_text(html_doc, encoding="utf-8")

        if has_quiz:
            questions = questions_per_chapter.get(cid, [])
            fieldsets = []
            for q in questions:
                qid = q["id"]
                prompt_vals = get_field(quizzes_by_lang, qid, "prompt")
                opt_blocks = []
                for opt in q["options"]:
                    key = opt["key"]
                    text_vals = {}
                    for l in LANGS:
                        lang_q = quizzes_by_lang[l].get(qid)
                        lang_opt = None
                        if lang_q:
                            lang_opt = next((o["text"] for o in lang_q["options"] if o["key"] == key), None)
                        text_vals[l] = lang_opt or opt["text"]
                    label_spans = "\n".join(
                        f'<span data-lang="{l}">{esc(text_vals[l])}</span>' for l in LANGS
                    )
                    opt_blocks.append(
                        f'      <label class="option"><input type="radio" name="q-{qid}" value="{key}">'
                        f'<span class="option-key">{key}.</span> {label_spans}</label>'
                    )
                fieldsets.append(f"""    <fieldset data-question-id="{qid}" data-correct-key="{q['correctKey']}">
      <legend>{multi_lang_block("span", {l: esc(prompt_vals[l]) for l in LANGS})}</legend>
{chr(10).join(opt_blocks)}
      <p class="option-feedback" hidden></p>
    </fieldset>""")

            quiz_body = f"""<section class="quiz" data-chapter-id="{cid}" data-total-questions="{len(questions)}">
  <h1>{multi_lang_block("span", {l: esc(title_vals[l]) for l in LANGS})}</h1>
{chr(10).join(fieldsets)}
  <p class="quiz-error" id="quiz-error" hidden>{multi_lang_block("span", {l: esc(LABELS['answer_all'][l]) for l in LANGS})}</p>
  <p class="quiz-result" id="quiz-result" hidden>{multi_lang_block("span", {l: esc(LABELS['score_label'][l]) for l in LANGS})} <strong id="quiz-score"></strong></p>
  <button type="button" id="submit-quiz" class="button">{multi_lang_block("span", {l: esc(LABELS['submit'][l]) for l in LANGS})}</button>
</section>
{nav_links(f"../chapters/{cid}.html", LABELS["back_to_chapter"], None, None)}
<nav class="page-nav" id="quiz-continue-nav" hidden>
  <span></span>
  <a class="nav-next" id="continue-link" href="#">{multi_lang_block("span", {l: esc(LABELS['continue'][l]) for l in LANGS})}</a>
</nav>"""

            quiz_html = page_shell(title_vals, quiz_body, css_rel="../css/styles.css", js_rel="../js", home_rel="../index.html")
            quiz_html = quiz_html.replace("</body>", '<script src="../js/progress.js"></script>\n<script src="../js/generated-quiz-meta.js"></script>\n<script src="../js/quiz.js"></script>\n</body>')
            (quizzes_dir / f"{cid}.html").write_text(quiz_html, encoding="utf-8")

            if i + 1 < len(en_chapters):
                after_next = en_chapters[i + 1]
                continue_href = f"../chapters/{after_next['id']}.html"
            else:
                continue_href = "../summary.html"
            quiz_meta.append({
                "id": cid,
                "order": ch["order"],
                "totalQuestions": len(questions),
                "title": title_vals,
                "chapterUrl": f"chapters/{cid}.html",
                "quizUrl": f"quizzes/{cid}.html",
                "continueUrl": continue_href,
            })

    return en_chapters, quiz_meta


def build_index(en_chapters, chapters_by_lang):
    items = []
    for ch in en_chapters:
        cid = ch["id"]
        title_vals = get_field(chapters_by_lang, cid, "title")
        badge = (
            '<span class="badge">' + multi_lang_block("span", {"en": "Quiz", "kn": "ಕ್ವಿಜ್", "te": "క్విజ్"}) + "</span>"
            if ch["hasQuiz"] else ""
        )
        items.append(
            f'  <li><a href="chapters/{cid}.html">{multi_lang_block("span", {l: esc(title_vals[l]) for l in LANGS})}</a>{badge}</li>'
        )

    intro_vals = {
        "en": [
            "His Divine Grace A.C. Bhaktivedanta Swami Prabhupada — lovingly known as Srila Prabhupada — was a humble saint who, at 69, crossed the ocean alone with a few rupees and a trunk of books, and went on to inspire a worldwide movement. This site retells his life story chapter by chapter from the SRESTHA camp book, with a short quiz after each chapter.",
            "This site presents the written lessons and reflections from the SRESTHA book. The printed camp book also includes illustrated comic-style storytelling for each chapter — ask your camp coordinator for a copy!",
            "Read every chapter, take each chapter's quiz, and if your combined score reaches 70% you can generate a certificate of completion.",
        ],
        "kn": [
            "ಪರಮ ಪೂಜ್ಯ ಎ.ಸಿ. ಭಕ್ತಿವೇದಾಂತ ಸ್ವಾಮಿ ಪ್ರಭುಪಾದರು — ಪ್ರೀತಿಯಿಂದ ಶ್ರೀಲ ಪ್ರಭುಪಾದರೆಂದು ಕರೆಯಲ್ಪಡುವವರು — 69ನೇ ವಯಸ್ಸಿನಲ್ಲಿ ಕೆಲವು ರೂಪಾಯಿಗಳು ಮತ್ತು ಪುಸ್ತಕಗಳ ಪೆಟ್ಟಿಗೆಯೊಂದಿಗೆ ಏಕಾಂಗಿಯಾಗಿ ಸಾಗರ ದಾಟಿ, ವಿಶ್ವವ್ಯಾಪಿ ಆಂದೋಲನಕ್ಕೆ ಸ್ಫೂರ್ತಿಯಾದ ವಿನಮ್ರ ಸಂತರು. ಈ ತಾಣವು SRESTHA ಶಿಬಿರದ ಪುಸ್ತಕದಿಂದ ಅವರ ಜೀವನ ಕಥೆಯನ್ನು ಅಧ್ಯಾಯವಾರು ಮರುಕಥಿಸುತ್ತದೆ, ಪ್ರತಿ ಅಧ್ಯಾಯದ ನಂತರ ಒಂದು ಸಣ್ಣ ಕ್ವಿಜ್‌ನೊಂದಿಗೆ.",
            "ಈ ತಾಣವು SRESTHA ಪುಸ್ತಕದ ಪಠ್ಯ ಪಾಠಗಳು ಮತ್ತು ಚಿಂತನೆಗಳನ್ನು ಪ್ರಸ್ತುತಪಡಿಸುತ್ತದೆ. ಮುದ್ರಿತ ಶಿಬಿರ ಪುಸ್ತಕದಲ್ಲಿ ಪ್ರತಿ ಅಧ್ಯಾಯಕ್ಕೂ ಚಿತ್ರಕಥೆ ಶೈಲಿಯ ನಿರೂಪಣೆ ಕೂಡ ಇದೆ — ಒಂದು ಪ್ರತಿಗಾಗಿ ನಿಮ್ಮ ಶಿಬಿರ ಸಂಯೋಜಕರನ್ನು ಕೇಳಿ!",
            "ಪ್ರತಿ ಅಧ್ಯಾಯವನ್ನು ಓದಿ, ಪ್ರತಿ ಅಧ್ಯಾಯದ ಕ್ವಿಜ್ ತೆಗೆದುಕೊಳ್ಳಿ, ಮತ್ತು ನಿಮ್ಮ ಒಟ್ಟು ಅಂಕಗಳು 70% ತಲುಪಿದರೆ ಪೂರ್ಣಗೊಳಿಸಿದ ಪ್ರಮಾಣಪತ್ರವನ್ನು ಪಡೆಯಬಹುದು.",
        ],
        "te": [
            "పరమ పూజ్య ఎ.సి. భక్తివేదాంత స్వామి ప్రభుపాదులు — ప్రేమతో శ్రీల ప్రభుపాదులుగా పిలువబడేవారు — 69వ యేట కొన్ని రూపాయలు, పుస్తకాల పెట్టెతో ఒంటరిగా సముద్రం దాటి, ప్రపంచవ్యాప్త ఉద్యమానికి స్ఫూర్తినిచ్చిన వినయశీలి సాధువు. ఈ సైట్ SRESTHA క్యాంప్ పుస్తకం నుండి ఆయన జీవిత కథను అధ్యాయాల వారీగా తిరిగి చెబుతుంది, ప్రతి అధ్యాయం తర్వాత ఒక చిన్న క్విజ్‌తో.",
            "ఈ సైట్ SRESTHA పుస్తకంలోని పాఠ్య పాఠాలు, ఆలోచనలను అందిస్తుంది. ముద్రిత క్యాంప్ పుస్తకంలో ప్రతి అధ్యాయానికి చిత్రకథ శైలి కథనం కూడా ఉంది — ఒక ప్రతి కోసం మీ క్యాంప్ కోఆర్డినేటర్‌ను అడగండి!",
            "ప్రతి అధ్యాయం చదవండి, ప్రతి అధ్యాయం క్విజ్ తీసుకోండి, మీ మొత్తం స్కోరు 70% చేరితే పూర్తి చేసిన ధృవీకరణ పత్రాన్ని పొందవచ్చు.",
        ],
    }

    body = f"""<section class="hero">
  <h1>{multi_lang_block("span", {l: esc(SITE_TITLE[l]) for l in LANGS})}</h1>
{render_paragraphs(intro_vals)}
  <a class="button" href="chapters/{en_chapters[0]['id']}.html">{multi_lang_block("span", {
      "en": esc("Start reading →"), "kn": esc("ಓದಲು ಪ್ರಾರಂಭಿಸಿ →"), "te": esc("చదవడం ప్రారంభించండి →"),
  })}</a>
</section>
<section class="chapter-list">
  <h2>{multi_lang_block("span", {"en": esc("Chapters"), "kn": esc("ಅಧ್ಯಾಯಗಳು"), "te": esc("అధ్యాయాలు")})}</h2>
  <ol>
{chr(10).join(items)}
  </ol>
</section>"""

    html_doc = page_shell({l: SITE_TITLE[l] for l in LANGS}, body)
    (ROOT / "index.html").write_text(html_doc, encoding="utf-8")


def build_summary():
    body = f"""<section class="summary">
  <h1>{multi_lang_block("span", {"en": esc("Your Results"), "kn": esc("ನಿಮ್ಮ ಫಲಿತಾಂಶಗಳು"), "te": esc("మీ ఫలితాలు")})}</h1>
  <div id="summary-root"></div>
</section>"""
    html_doc = page_shell(
        {"en": "Your Results", "kn": "ನಿಮ್ಮ ಫಲಿತಾಂಶಗಳು", "te": "మీ ఫలితాలు"}, body
    )
    html_doc = html_doc.replace("</body>", '<script src="js/progress.js"></script>\n<script src="js/generated-quiz-meta.js"></script>\n<script src="js/summary.js"></script>\n</body>')
    (ROOT / "summary.html").write_text(html_doc, encoding="utf-8")


def build_certificate():
    labels = {
        "heading": {"en": "Certificate of Completion", "kn": "ಪೂರ್ಣಗೊಳಿಸಿದ ಪ್ರಮಾಣಪತ್ರ", "te": "పూర్తి చేసిన ధృవీకరణ పత్రం"},
        "name_label": {"en": "Enter your name:", "kn": "ನಿಮ್ಮ ಹೆಸರನ್ನು ನಮೂದಿಸಿ:", "te": "మీ పేరు నమోదు చేయండి:"},
        "generate": {"en": "Generate certificate", "kn": "ಪ್ರಮಾಣಪತ್ರ ರಚಿಸಿ", "te": "ధృవీకరణ పత్రం రూపొందించండి"},
        "name_error": {"en": "Please enter your name.", "kn": "ದಯವಿಟ್ಟು ನಿಮ್ಮ ಹೆಸರನ್ನು ನಮೂದಿಸಿ.", "te": "దయచేసి మీ పేరు నమోదు చేయండి."},
        "print": {"en": "Print / Save as PDF", "kn": "ಮುದ್ರಿಸಿ / PDF ಆಗಿ ಉಳಿಸಿ", "te": "ప్రింట్ / PDFగా సేవ్ చేయండి"},
    }
    body = f"""<section class="certificate-page">
  <h1>{multi_lang_block("span", {l: esc(labels['heading'][l]) for l in LANGS})}</h1>
  <form id="certificate-form" class="certificate-form">
    <label for="certificate-name">{multi_lang_block("span", {l: esc(labels['name_label'][l]) for l in LANGS})}</label>
    <input type="text" id="certificate-name" name="certificate-name" required>
    <p class="field-error" id="name-error" hidden>{multi_lang_block("span", {l: esc(labels['name_error'][l]) for l in LANGS})}</p>
    <button type="submit" class="button" id="generate-certificate">{multi_lang_block("span", {l: esc(labels['generate'][l]) for l in LANGS})}</button>
  </form>
  <section id="certificate-root" hidden></section>
  <button type="button" class="button" id="print-certificate" hidden>{multi_lang_block("span", {l: esc(labels['print'][l]) for l in LANGS})}</button>
</section>"""
    html_doc = page_shell(
        {"en": "Certificate of Completion", "kn": "ಪ್ರಮಾಣಪತ್ರ", "te": "ధృవీకరణ పత్రం"}, body
    )
    html_doc = html_doc.replace("</body>", '<script src="js/progress.js"></script>\n<script src="js/generated-quiz-meta.js"></script>\n<script src="js/certificate.js"></script>\n</body>')
    (ROOT / "certificate.html").write_text(html_doc, encoding="utf-8")


def write_quiz_meta(quiz_meta):
    js_dir = ROOT / "js"
    js_dir.mkdir(exist_ok=True)
    content = "// Generated by scripts/generate_pages.py — do not edit by hand.\nwindow.QUIZ_CHAPTERS = " + json.dumps(quiz_meta, ensure_ascii=False, indent=2) + ";\n"
    (js_dir / "generated-quiz-meta.js").write_text(content, encoding="utf-8")


def main():
    chapters_data = {l: load(l, "chapters") for l in LANGS}
    quizzes_data = {l: load(l, "quizzes") for l in LANGS}

    if not chapters_data["en"] or not quizzes_data["en"]:
        raise SystemExit("content/data/en/{chapters,quizzes}.json are required")

    chapters_by_lang = {l: by_id(chapters_data[l] or []) for l in LANGS}

    en_chapters, quiz_meta = build_chapters(chapters_data, quizzes_data)
    build_index(en_chapters, chapters_by_lang)
    build_summary()
    build_certificate()
    write_quiz_meta(quiz_meta)

    print(f"Generated index.html, {len(en_chapters)} chapter pages, {len(quiz_meta)} quiz pages, summary.html, certificate.html, js/generated-quiz-meta.js")


if __name__ == "__main__":
    main()
