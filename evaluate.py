"""PART: HAZIQ. Measure ADATBOT on the TEST set and save the results.

Run:  python eval/evaluate.py
      python eval/evaluate.py path/to/classmate_questions.csv

The CSV needs two columns: question, expected_id (use OOS for off-topic).
"""
import csv
import json
import sys
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import classification_report

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from adatbot.engine import AdatBot, questions_of, read_csv  # noqa: E402
from adatbot.nlp import detect_language  # noqa: E402

path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "eval" / "test_questions.csv"
rows = read_csv(path)
bot = AdatBot()
known = [r for r in rows if r["expected_id"] != "OOS"]
unknown = [r for r in rows if r["expected_id"] == "OOS"]


def retrieval_scores(items, rank_ids):
    """Top-1, Recall@3 and MRR. rank_ids(question) returns every entry id, best first."""
    places = [rank_ids(r["question"]).index(r["expected_id"]) + 1 for r in items]
    n = len(places)
    return {"n": n, "top1": sum(p == 1 for p in places) / n,
            "recall_at_3": sum(p <= 3 for p in places) / n, "mrr": sum(1 / p for p in places) / n}


def full_rank(question):
    return [e["id"] for e, _ in bot.rank(question, k=len(bot.entries))]


# Baseline: plain word TF-IDF, no concept lexicon, stemming, stopwords or character n-grams.
texts, owners = zip(*[(q, e["id"]) for e in bot.entries for q in questions_of(e)])
plain = TfidfVectorizer()
plain_matrix = plain.fit_transform(texts)


def baseline_rank(question):
    scores = (plain_matrix @ plain.transform([question]).T).toarray().ravel()
    best = {}
    for owner, score in zip(owners, scores):
        best[owner] = max(best.get(owner, 0.0), score)
    return sorted(best, key=lambda i: -best[i])


log, y_true, y_pred = [], [], []
for r in rows:
    reply = bot.reply(r["question"])
    expected = r["expected_id"]
    if reply.kind == "answer":
        given = reply.entry["id"]
        result = "correct" if given == expected else "wrong answer"
    elif reply.kind == "clarify":
        given = " or ".join(e["id"] for e in reply.options)
        result = "asked, right option offered" if expected in [e["id"] for e in reply.options] else "asked, no right option"
    else:
        given = reply.kind
        result = "correct" if expected == "OOS" and reply.kind == "fallback" else "missed (said not sure)"
    top = bot.rank(r["question"], 1)[0]
    y_true.append("off_topic" if expected == "OOS" else bot.by_id[expected]["topic"])
    y_pred.append("off_topic" if reply.kind == "fallback" else top[0]["topic"])
    log.append({"question": r["question"], "language": detect_language(r["question"]), "expected_id": expected,
                "given": given, "score": round(top[1], 3), "result": result})

en = [r for r in known if detect_language(r["question"]) == "en"]
ms = [r for r in known if detect_language(r["question"]) == "ms"]
summary = {
    "questions": len(rows), "in_domain": len(known), "off_topic": len(unknown), "config": bot.config,
    "retrieval": {"adatbot": retrieval_scores(known, full_rank), "baseline_plain_tfidf": retrieval_scores(known, baseline_rank),
                  "adatbot_english": retrieval_scores(en, full_rank) if en else None,
                  "adatbot_malay": retrieval_scores(ms, full_rank) if ms else None},
    "replies_in_domain": {}, "replies_off_topic": {},
    "topic_report": classification_report(y_true, y_pred, output_dict=True, zero_division=0),
}
for item in log:
    group = "replies_off_topic" if item["expected_id"] == "OOS" else "replies_in_domain"
    summary[group][item["result"]] = summary[group].get(item["result"], 0) + 1

out = ROOT / "eval" / "results"
out.mkdir(exist_ok=True)
(out / f"{path.stem}_summary.json").write_text(json.dumps(summary, indent=2))
with open(out / f"{path.stem}_log.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, log[0].keys())
    writer.writeheader()
    writer.writerows(log)

print(f"{len(known)} in-domain and {len(unknown)} off-topic questions")
for name, s in summary["retrieval"].items():
    if s:
        print(f"  {name:22} n={s['n']:3}  Top-1 {s['top1']:.1%}  Recall@3 {s['recall_at_3']:.1%}  MRR {s['mrr']:.3f}")
print("In-domain replies:", summary["replies_in_domain"])
print("Off-topic replies:", summary["replies_off_topic"])
print(classification_report(y_true, y_pred, zero_division=0))
