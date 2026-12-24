"""PART: WAN IMRAN. Retrieval, decision rules and conversation state."""
import csv
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .nlp import content_text, detect_language, index_terms, normalise, tokenise

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

TOPICS = {
    "dress": ("Dress code", "Pakaian"),
    "greetings": ("Greetings and gestures", "Salam dan isyarat"),
    "dining": ("Dining", "Adab makan"),
    "visits": ("Home visits and gifts", "Ziarah dan hadiah"),
    "language": ("Language basics", "Asas bahasa"),
    "worship": ("Places of worship", "Rumah ibadat"),
    "festivals": ("Festivals", "Perayaan"),
    "taboos": ("Taboos", "Pantang larang"),
    "ramadan": ("Ramadan and halal", "Ramadan dan halal"),
    "public": ("Public behaviour", "Tingkah laku awam"),
}

# Rules for messages that are not questions. The whole message must match.
SMALL_TALK = [
    ("greet", r"(hi+|hello+|hey+|hai+|helo+|salam|assalamualaikum|good (morning|afternoon|evening)|selamat (pagi|petang|malam|tengah hari|sejahtera))( adatbot| bot| there| semua)?",
     "Hello! I'm ADATBOT. Ask me about Malaysian customs and etiquette, for example \"What should I wear to a mosque?\"",
     "Hai! Saya ADATBOT. Tanya saya tentang adat dan adab di Malaysia, contohnya \"Nak pakai apa kalau masuk masjid?\""),
    ("thanks", r"(ok(ay)? |oke?y? )?(thanks?|thank you|terima kasih|tq)( so much| very much| banyak| adatbot| bot)?",
     "You're welcome! Ask me anything else about Malaysian customs.",
     "Sama-sama! Tanya lagi jika ada soalan lain tentang adat Malaysia."),
    ("bye", r"(bye+|goodbye|bai|selamat tinggal|jumpa lagi|see you)( bot| adatbot)?",
     "Goodbye, and enjoy Malaysia!", "Jumpa lagi!"),
    ("help", r"(help|what can you do|who are you|what are you|siapa (awak|kau|anda)|apa (awak|kau|anda) boleh buat|bantuan|tolong)",
     "I answer questions about 10 topics: dress code, greetings, dining, home visits and gifts, language basics, places of worship, festivals, taboos, Ramadan and halal, and public behaviour. I give general information, not religious rulings or legal advice.",
     "Saya menjawab soalan tentang 10 topik: pakaian, salam dan isyarat, adab makan, ziarah dan hadiah, asas bahasa, rumah ibadat, perayaan, pantang larang, Ramadan dan halal, serta tingkah laku awam. Ini maklumat umum, bukan hukum agama atau nasihat undang-undang."),
]
TEXT = {
    "fallback": ("I'm not sure about that. I only know about Malaysian customs and etiquette. Try rephrasing, or pick a topic from the menu.",
                 "Maaf, saya tidak pasti. Saya hanya tahu tentang adat dan adab di Malaysia. Cuba ubah ayat soalan, atau pilih topik dalam menu."),
    "clarify": ("Did you mean A or B?", "Adakah anda maksudkan A atau B?"),
}


@dataclass
class Reply:
    kind: str                      # answer, clarify, fallback or small_talk
    text: str
    lang: str
    entry: dict | None = None
    options: list = field(default_factory=list)   # two entries when kind == clarify
    sources: list = field(default_factory=list)
    trace: dict = field(default_factory=dict)     # what the pipeline did


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_kb():
    entries = []
    for path in sorted(DATA.glob("kb_*.csv")):
        entries.extend(read_csv(path))
    return entries


def questions_of(entry):
    """All stored phrasings of one entry, in both languages."""
    out = []
    for lang in ("en", "ms"):
        out.append(entry[f"question_{lang}"])
        out.extend(v.strip() for v in entry[f"variants_{lang}"].split("|") if v.strip())
    return out


class AdatBot:
    def __init__(self, entries=None, config=None):
        self.entries = entries or load_kb()
        self.config = config or json.loads((ROOT / "config.json").read_text())
        self.by_id = {e["id"]: e for e in self.entries}
        self.sources = {s["source_id"]: s for s in read_csv(DATA / "sources.csv")}
        phrasings = [(q, i) for i, e in enumerate(self.entries) for q in questions_of(e)]
        texts = [q for q, _ in phrasings]
        self.owner = np.array([i for _, i in phrasings])
        self.exact = {normalise(q): i for q, i in phrasings}
        self.word_vec = TfidfVectorizer(analyzer=self._word_features, sublinear_tf=True)
        self.char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True,
                                        preprocessor=content_text)
        self.word_matrix = self.word_vec.fit_transform(texts)
        self.char_matrix = self.char_vec.fit_transform(texts)

    @staticmethod
    def _word_features(text):
        terms = index_terms(text)
        return terms + [f"{a} {b}" for a, b in zip(terms, terms[1:])]

    def rank(self, query, k=5):
        """Rank entries by weighted cosine similarity. Best phrasing counts."""
        w = self.config["word_weight"]
        word = (self.word_matrix @ self.word_vec.transform([query]).T).toarray().ravel()
        char = (self.char_matrix @ self.char_vec.transform([query]).T).toarray().ravel()
        word = word * self._coverage(query)
        scores = np.zeros(len(self.entries))
        np.maximum.at(scores, self.owner, w * word + (1 - w) * char)
        exact = self.exact.get(normalise(query))
        if exact is not None:
            scores[exact] = 1.01  # a stored phrasing, word for word, always wins
        order = np.argsort(-scores, kind="stable")[:k]
        return [(self.entries[i], float(scores[i])) for i in order]

    def _coverage(self, query):
        """Share of the query's terms that the notebook has seen, from 0 to 1.

        TF-IDF silently drops unknown words, which makes off-topic questions
        look more similar than they are. This factor corrects for that.
        """
        terms = index_terms(query)
        if not terms:
            return 1.0
        known = sum(t in self.word_vec.vocabulary_ for t in terms)
        return (known / len(terms)) ** self.config["coverage_power"]

    def reply(self, message, pending=None, lang=None):
        """Answer one message.

        pending: the two entry ids offered in the previous turn, if any.
        lang: "en" or "ms" to force the reply language, None to detect it.
        """
        out_lang = lang or detect_language(message)
        clean = normalise(message)
        choice = self._pending_choice(clean, pending)
        if choice:
            return self.answer(choice, lang or detect_language(message), {"step": "clarification resolved"})
        for name, pattern, en, ms in SMALL_TALK:
            if re.fullmatch(pattern, clean):
                if not lang and re.search(r"\b(hai|helo|salam|assalamualaikum|selamat|terima|tq|bai|jumpa|siapa|apa|bantuan|tolong)\b", clean):
                    out_lang = "ms"
                return Reply("small_talk", en if out_lang == "en" else ms, out_lang, trace={"step": f"rule: {name}"})
        ranked = self.rank(message)
        (top, s1), (second, s2) = ranked[0], ranked[1]
        trace = {"step": "retrieval", "language": out_lang, "tokens": tokenise(message),
                 "index_terms": index_terms(message),
                 "top_matches": [{"id": e["id"], "question": e[f"question_{out_lang}"], "score": round(s, 3)} for e, s in ranked],
                 "threshold": self.config["threshold"], "margin": self.config["margin"]}
        if s1 < self.config["threshold"]:
            return Reply("fallback", self._t("fallback", out_lang), out_lang, trace=trace)
        if s1 - s2 < self.config["margin"] and s1 < self.config["sure"]:
            return Reply("clarify", self._t("clarify", out_lang), out_lang, options=[top, second], trace=trace)
        return self.answer(top["id"], out_lang, trace)

    def answer(self, entry_id, lang, trace=None):
        entry = self.by_id[entry_id]
        sources = [self.sources[s] for s in entry["source_ids"].split("|")]
        return Reply("answer", entry[f"answer_{lang}"], lang, entry=entry, sources=sources, trace=trace or {})

    @staticmethod
    def _pending_choice(clean, pending):
        if not pending:
            return None
        if re.fullmatch(r"(a|1|option a|pilihan a|yang pertama|pertama|the first( one)?|first)", clean):
            return pending[0]
        if re.fullmatch(r"(b|2|option b|pilihan b|yang kedua|kedua|the second( one)?|second)", clean):
            return pending[1]
        return None

    @staticmethod
    def _t(key, lang):
        return TEXT[key][0 if lang == "en" else 1]
