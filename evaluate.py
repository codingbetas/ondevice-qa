"""Run:   python evaluate.py bm25      (or hybrid)
Then fill the 'correct' and 'made_up' columns with 1 or 0 by hand, and:
Score: python evaluate.py score results_bm25.csv"""
import csv, sys

def run(mode):
    import rag
    rows = list(csv.DictReader(open("questions.csv", encoding="utf-8-sig")))
    rag.answer("warm up", mode)               # keep model loading out of the timings
    out = []
    for r in rows:
        text, passages, secs = rag.answer(r["question"], mode)
        out.append({**r, "answer": text, "pages_used": " ".join(str(p["page"]) for p in passages),
                    "seconds": round(secs, 2), "memory_gb": round(rag.memory_gb(), 2),
                    "correct": "", "made_up": ""})
        print(r["id"], f"{secs:.1f}s", text[:80])
    with open(f"results_{mode}.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=out[0].keys())
        w.writeheader()
        w.writerows(out)

def score(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    if any(r[k] not in ("0", "1") for r in rows for k in ("correct", "made_up")):
        sys.exit("Fill every 'correct' and 'made_up' cell with 1 or 0 first.")
    for name in ("easy", "hard", "missing", None):
        group = [r for r in rows if name is None or r["type"] == name]
        if group:
            print(f"{name or 'ALL':8} correct {sum(int(r['correct']) for r in group)}/{len(group)}"
                  f"  made up {sum(int(r['made_up']) for r in group)}")
    print(f"avg seconds {sum(float(r['seconds']) for r in rows) / len(rows):.2f}")
    print(f"peak model memory {max(float(r['memory_gb']) for r in rows):.2f} GB")

if __name__ == "__main__":
    score(sys.argv[2]) if sys.argv[1] == "score" else run(sys.argv[1])
