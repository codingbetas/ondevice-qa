"""On-device Q&A over one PDF. Everything runs locally through Ollama."""
import json, math, os, re, sys, time
from collections import Counter
from functools import lru_cache
import requests
from pypdf import PdfReader

OLLAMA = "http://localhost:11434"
LLM = os.getenv("LLM", "qwen2.5:1.5b")          # about 3.1B parameters
EMBED = "nomic-embed-text"
MODE = os.getenv("MODE", "bm25")              # bm25 (before) or hybrid (after)
PDF = os.getenv("PDF", "data/curriculum.pdf")
TOP_K = 4

def chunk_pages(path, size=180, overlap=40):
    chunks = []
    for page_no, page in enumerate(PdfReader(path).pages, 1):
        words = (page.extract_text() or "").split()
        for i in range(0, len(words), size - overlap):
            chunks.append({"page": page_no, "text": " ".join(words[i:i + size])})
    if not chunks:
        sys.exit("No text found. Is this a scanned PDF?")
    return chunks

def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())

def bm25(query, docs, k1=1.5, b=0.75):
    tf = [Counter(tokens(d)) for d in docs]
    avg = sum(sum(t.values()) for t in tf) / len(tf)
    scores = [0.0] * len(docs)
    for q in set(tokens(query)):
        df = sum(q in t for t in tf)
        idf = math.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
        for i, t in enumerate(tf):
            norm = k1 * (1 - b + b * sum(t.values()) / avg)
            scores[i] += idf * t[q] * (k1 + 1) / (t[q] + norm)
    return scores

def embed(texts):
    out = []
    for i in range(0, len(texts), 32):
        r = requests.post(f"{OLLAMA}/api/embed", json={"model": EMBED, "input": texts[i:i + 32]}, timeout=600)
        r.raise_for_status()
        out += r.json()["embeddings"]
    return out

@lru_cache(maxsize=1)
def index():
    return chunk_pages(PDF)

@lru_cache(maxsize=1)
def vectors():
    return embed(["search_document: " + c["text"] for c in index()])

def ranking(scores):
    return sorted(range(len(scores)), key=lambda i: -scores[i])

def retrieve(question, mode=MODE):
    chunks = index()
    keyword = ranking(bm25(question, [c["text"] for c in chunks]))
    if mode == "bm25":
        return [chunks[i] for i in keyword[:TOP_K]]
    q = embed(["search_query: " + question])[0]
    cos = [sum(a * b for a, b in zip(q, v)) / (math.hypot(*q) * math.hypot(*v)) for v in vectors()]
    fused = Counter()                          # reciprocal rank fusion
    for order in (keyword, ranking(cos)):
        for rank, i in enumerate(order):
            fused[i] += 1 / (60 + rank)
    return [chunks[i] for i, _ in fused.most_common(TOP_K)]

def answer(question, mode=MODE):
    start = time.time()
    passages = retrieve(question, mode)
    context = "\n\n".join(f"[Page {p['page']}] {p['text']}" for p in passages)
    prompt = (
        "Answer the question using ONLY the passages below. Be brief and cite the page "
        "like (p. 12). If the passages do not contain the answer, reply exactly: "
        f"NOT IN DOCUMENT\n\n{context}\n\nQuestion: {question}\nAnswer:"
    )
    r = requests.post(f"{OLLAMA}/api/generate", timeout=600, json={
        "model": LLM, "prompt": prompt, "stream": False,
        "options": {"temperature": 0, "seed": 42, "num_ctx": 4096}})
    r.raise_for_status()
    return r.json()["response"].strip(), passages, time.time() - start

def memory_gb():
    models = requests.get(f"{OLLAMA}/api/ps", timeout=30).json()["models"]
    return sum(m["size"] for m in models) / 1e9

if __name__ == "__main__":
    text, passages, secs = answer(" ".join(sys.argv[1:]))
    print(f"{text}\n\n({secs:.1f}s)")
    for p in passages:
        print(f"\n--- page {p['page']} ---\n{p['text']}")
