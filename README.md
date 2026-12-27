# On-device curriculum assistant

Answers questions about the AICTE AI&DS model curriculum and shows the pages it used.
Runs locally on Ollama: no cloud model, no API key.

## Run it (Windows, under 10 minutes on a decent connection)
Needs Python 3.10+ and [Ollama](https://ollama.com). In Command Prompt, inside this folder:

```
ollama pull qwen2.5:1.5b
ollama pull nomic-embed-text
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
set LLM=qwen2.5:1.5b
set MODE=hybrid
streamlit run app.py
```

The document must be at `data/curriculum.pdf`
([source](https://aicte.gov.in/sites/default/files/CS%20(AIDS).pdf)).
The first answer is slow while the model loads and the PDF is embedded.

## Results (25 questions: 10 easy, 10 hard, 5 not in the document)
One change tested: retrieval method.

| Measure | Before (keyword, bm25) | After (hybrid) |
|---|---|---|
| Easy | 7/10 | 7/10 |
| Hard | 5/10 | 6/10 |
| Not in document | 4/5 | 4/5 |
| Total correct | 16/25 (64%) | 17/25 (68%) |
| Answers made up | 7 | 6 |
| Average response time | 4.75 s | 6.83 s |
| Model memory | 1.17 GB | 1.49 GB |

Hybrid gained one question and was slower and heavier. That is too small a gain to call a clear win.

## Three worst failures and next fixes
1. Basic vs Engineering Science: the answer contradicts the numbers. Fix: do comparisons in code.
2. Computer Networks: wrong semester and credits. Fix: keep table rows together when chunking.
3. Data Structures books: listed books from another course. Fix: chunk by course heading.

## Limits
Page numbers are PDF page positions. Answers need checking against the shown passages.
