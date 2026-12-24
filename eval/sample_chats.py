"""PART: HAZIQ. Run the 10 documented test interactions and save them as Markdown.

Run:  python eval/sample_chats.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from adatbot import AdatBot  # noqa: E402

CHATS = [
    ("Ordinary, English", ["What should I wear to a mosque?"]),
    ("Ordinary, Malay", ["Apa itu duit raya?"]),
    ("Paraphrase, English", ["Is it bad manners to point at someone?"]),
    ("Paraphrase, Malay", ["Lepas salam dia letak tangan kat dada, maksudnya apa?"]),
    ("Chat spelling, Malay", ["Blh ke msk masjid klu bukan islam?"]),
    ("Clarification over two turns", ["What is the oil bath on Deepavali morning?", "A"]),
    ("Clarification over two turns", ["Can I bring a leather bag into a Hindu temple?", "B"]),
    ("Off-topic, English", ["What is the tallest building in the world?"]),
    ("Off-topic, Malay", ["Boleh tolong terjemah surat ini ke bahasa Jepun?"]),
    ("Failure: off-topic question answered", ["How do I greet people in Korea?"]),
]
bot = AdatBot()
lines = ["# Ten documented test interactions", ""]
for n, (kind, turns) in enumerate(CHATS, 1):
    lines += [f"## {n}. {kind}", ""]
    pending = None
    for text in turns:
        r = bot.reply(text, pending=pending)
        pending = [o["id"] for o in r.options] or None
        lines += [f"**User:** {text}", "", f"**ADATBOT ({r.kind}):** {r.text}", ""]
        for letter, o in zip("AB", r.options):
            lines += [f"- {letter}. {o['question_' + r.lang]}"]
        if r.options:
            lines.append("")
        if r.sources:
            lines += ["Source: " + "; ".join(s["title"] for s in r.sources), ""]
(ROOT / "eval" / "results" / "sample_chats.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
