import csv

marks = {  # file: (wrong answers, made-up answers)
    "results_bm25.csv":   ({6,7,8,11,12,16,19,20,25}, {7,8,11,12,16,19,25}),
    "results_hybrid.csv": ({6,7,8,11,12,16,20,25},    {7,11,12,16,20,25}),
}
for path, (wrong, made_up) in marks.items():
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["correct"] = "0" if int(r["id"]) in wrong else "1"
        r["made_up"] = "1" if int(r["id"]) in made_up else "0"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)