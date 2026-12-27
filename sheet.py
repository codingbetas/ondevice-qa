import csv
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

wb = Workbook()
summary = wb.active
summary.title = "Summary"
summary.append(["Measure", "Before (bm25)", "After (hybrid)"])
columns = []
for name, path in [("Before", "results_bm25.csv"), ("After", "results_hybrid.csv")]:
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    columns.append([
        f"{sum(int(r['correct']) for r in rows)}/{len(rows)}",
        sum(int(r["made_up"]) for r in rows),
        round(sum(float(r["seconds"]) for r in rows) / len(rows), 2),
        max(float(r["memory_gb"]) for r in rows)])
    ws = wb.create_sheet(name)
    ws.append(list(rows[0].keys()))
    for r in rows:
        ws.append(list(r.values()))
    for letter, width in zip("ABCDEFGHIJK", [5, 9, 45, 35, 8, 60, 16, 9, 10, 8, 8]):
        ws.column_dimensions[letter].width = width
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")

labels = ["Accuracy", "Answers made up", "Average seconds", "Model memory (GB)"]
for i, label in enumerate(labels):
    summary.append([label, columns[0][i], columns[1][i]])
for letter in "ABC":
    summary.column_dimensions[letter].width = 22
for ws in wb:
    for cell in ws[1]:
        cell.font = Font(bold=True)
wb.save("evaluation.xlsx")