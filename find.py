from pypdf import PdfReader

terms = ["induction program", "Electromagnetic", "Data Structures and Algorithms",
         "Quantum Mechanics", "Environmental Science"]
pages = [" ".join((p.extract_text() or "").split()) for p in PdfReader("data/curriculum.pdf").pages]

with open("found.txt", "w", encoding="utf-8") as f:
    for term in terms:
        hits = [(n, t) for n, t in enumerate(pages, 1) if term.lower() in t.lower()]
        f.write(f"\n##### {term}: pages {[n for n, _ in hits]}\n")
        for n, t in hits:
            f.write(f"\n--- page {n} ---\n{t}\n")
print("Done. Open found.txt")