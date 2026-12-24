"""PART: HAZIQ. Choose the weight, threshold and margin on the PRACTICE questions only
(dev_questions.csv and round1_questions.csv). Never on test_questions.csv.

Run:  python eval/tune.py          (prints the best settings)
      python eval/tune.py --save   (also writes them to config.json)
"""
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from adatbot.engine import AdatBot, read_csv  # noqa: E402

rows = read_csv(ROOT / "eval" / "dev_questions.csv") + read_csv(ROOT / "eval" / "round1_questions.csv")
bot = AdatBot()
results = []
for weight in (0.0, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 1.0):
    bot.config["word_weight"] = weight
    ranked = [(r["expected_id"], bot.rank(r["question"])) for r in rows]
    for threshold, margin in itertools.product([x / 100 for x in range(10, 61, 2)], (0.0, 0.02, 0.03, 0.05)):
        good = 0.0
        for expected, top in ranked:
            (e1, s1), (e2, s2) = top[0], top[1]
            if s1 < threshold:
                good += expected == "OOS"
            elif s1 - s2 < margin and s1 < bot.config["sure"]:
                good += 0.5 * (expected in (e1["id"], e2["id"]))  # right pair, but costs a turn
            else:
                good += expected == e1["id"]
        results.append((good / len(rows), weight, threshold, margin))
best = max(r[0] for r in results)
print("Best practice score:", round(best, 3))
ties = [r for r in results if r[0] == best]
for r in ties[:10]:
    print("  weight=%.1f threshold=%.2f margin=%.2f" % r[1:])
widest = max(r[3] for r in ties)  # when settings tie, prefer asking over guessing
ties = [r for r in ties if r[3] == widest]
_, weight, threshold, margin = ties[len(ties) // 2]  # middle of what is left
print("Chosen: weight=%.1f threshold=%.2f margin=%.2f" % (weight, threshold, margin))
if "--save" in sys.argv:
    bot.config.update(word_weight=weight, threshold=threshold, margin=margin)
    (ROOT / "config.json").write_text(json.dumps(bot.config, indent=2) + "\n")
    print("Saved to config.json")
