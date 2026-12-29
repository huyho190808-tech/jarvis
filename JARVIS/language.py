"""Tell which language a sentence is written in, so the voice always matches the words."""
import re, unicodedata

SCRIPTS = (("ja", r"[\u3040-\u30ff]"), ("ko", r"[\uac00-\ud7af]"), ("zh", r"[\u4e00-\u9fff]"), ("th", r"[\u0e00-\u0e7f]"),
           ("ar", r"[\u0600-\u06ff]"), ("hi", r"[\u0900-\u097f]"), ("ru", r"[\u0400-\u04ff]"))
VIETNAMESE = r"[\u1ea0-\u1ef9ăđơư]"   # letters no other language here uses
WORDS = {k: set(v.split()) for k, v in {
    "vi": "vâng không tôi ngài xong rồi ạ dạ chào xin",
    "en": "the is are was you your it this that i to of and what how can please open turn set my on off sir yes not for with "
          "do have now done sorry volume lock play next lights",
    "fr": "le les est vous votre je et une des pour pas avec bonjour monsieur oui ouvre ouvrez quel quelle merci",
    "de": "der die das ist sie ich und nicht ein eine mit für bitte öffne wie herr danke heute",
    "es": "el los las es usted yo y una por para con abre qué cómo señor sí gracias está hoy",
    "pt": "o os você eu e uma não com abra senhor sim obrigado está hoje",
    "it": "il gli è lei io sono una per non apri che signore sì grazie oggi",
    "id": "yang dan adalah saya anda tidak untuk dengan buka apa tuan ya terima kasih ini itu",
}.items()}

def detect(text, hint=None):
    """Language code of the text, or the hint when the words give no clue."""
    t = unicodedata.normalize("NFC", text or "").lower()
    for code, pattern in SCRIPTS:
        if re.search(pattern, t):
            return code
    words = re.findall(r"[^\W\d_]+", t)
    if not words:
        return hint
    marked = sum(bool(re.search(VIETNAMESE, w)) for w in words)
    if marked / len(words) >= 0.25:   # an English sentence may quote a Vietnamese title
        return "vi"
    scores = {code: sum(w in known for w in words) for code, known in WORDS.items()}
    best = max(scores.values())
    if not best:
        # plain ASCII words are not Vietnamese, whatever the label says
        return "en" if hint == "vi" and t.isascii() else hint
    return hint if scores.get(hint) == best else max(scores, key=scores.get)
