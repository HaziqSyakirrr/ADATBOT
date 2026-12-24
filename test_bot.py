"""PART: WAN IMRAN. Basic checks. Run with: python -m pytest tests"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from adatbot import AdatBot
from adatbot.engine import TOPICS, questions_of
from adatbot.nlp import detect_language, index_terms, tokenise

bot = AdatBot()


def test_notebook_is_complete():
    assert len(bot.entries) == 100 and len(bot.by_id) == 100
    for topic in TOPICS:
        assert sum(e["topic"] == topic for e in bot.entries) == 10
    for e in bot.entries:
        assert e["answer_en"] and e["answer_ms"] and len(questions_of(e)) == 6
        assert all(s in bot.sources for s in e["source_ids"].split("|"))


def test_stored_questions_find_their_own_entry():
    for e in bot.entries:
        for q in questions_of(e):
            assert bot.rank(q, 1)[0][0]["id"] == e["id"], q


def test_preprocessing():
    assert tokenise("Blh ke msk masjid?") == ["boleh", "ke", "masuk", "masjid"]
    assert index_terms("masjid") == index_terms("mosques")
    assert detect_language("macam mana nak salam") == "ms"
    assert detect_language("what should I wear") == "en"


def test_dialogue():
    assert bot.reply("hi").kind == "small_talk"
    assert bot.reply("write me a python program").kind == "fallback"
    pair = ["visits_01", "worship_10"]
    assert bot.reply("B", pending=pair).entry["id"] == "worship_10"
    assert bot.reply("What should I wear to a mosque?", lang="ms").text == bot.by_id["worship_01"]["answer_ms"]
    for odd in ("", "???", "🙂", "a" * 5000):
        assert bot.reply(odd).kind == "fallback"
