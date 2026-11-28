import re

# Words/phrases from the scoring table in the PDF.
BUY_WORDS = ["looking for", "need a", "need someone", "hiring", "recommend", "anyone know"]
SERVICE_WORDS = ["website", "web app", "logo", "seo", "app", "marketing", "video"]
MONEY_WORDS = ["budget", "pkr", "rs"]


def contains_word(words, text):
    """True if any word/phrase appears as a WHOLE word, ignoring case.
    \\b means "word boundary", so "happy" does not match "app"."""
    for word in words:
        if re.search(r"\b" + re.escape(word) + r"\b", text, re.IGNORECASE):
            return True
    return False


def score_lead(lead):
    """Takes a dict with post_text, contact, city. Returns (score, label)."""
    text = lead.get("post_text") or ""
    score = 0
    if contains_word(BUY_WORDS, text):
        score += 40
    if contains_word(SERVICE_WORDS, text):
        score += 20
    if contains_word(MONEY_WORDS, text) or "$" in text:
        score += 15
    if (lead.get("contact") or "").strip():
        score += 15
    if (lead.get("city") or "").strip():
        score += 10

    if score >= 80:
        label = "hot"
    elif score >= 50:
        label = "warm"
    else:
        label = "cold"
    return score, label
