# Document Assistant (LlamaIndex)

Upload a public PDF, ask questions, and get an answer with the file name and page numbers.
Information only, not legal or medical advice. Do not upload private documents: text is sent to Gemini and Groq.

This is the same job as my hand-written RAG chatbot, rebuilt with **LlamaIndex**. The framework replaces the
chunking, embedding, storage and search code I wrote by hand there.

## How it works

1. `load_pdf_pages` reads the PDF with pypdf: one LlamaIndex `Document` per page, with `file_name` and `page_label` metadata.
2. `VectorStoreIndex.from_documents` splits the pages into chunks, embeds them with Gemini and stores them.
3. `index.as_query_engine(similarity_top_k=5)` finds the 5 closest chunks and asks a Groq model to answer from them only.
4. Sources are the pages of the best-matching chunks (top 3, most relevant first). "I don't know" answers show no sources.
5. The index is saved in `storage/<file hash>`, so uploading the same PDF again does not use the embedding API again.

## Files

| File | Purpose |
|------|---------|
| `engine.py` | Index building, saving, querying, citations |
| `app.py` | Gradio page (one index per visitor session) |
| `docs/sample_policy.pdf` | A fictional 3-page policy with known facts, made by `tests/make_sample.py` |
| `tests/test_engine.py` | 5 offline tests |
| `tests/live_check.py` | 32 live checks with real API calls |

## Run it

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

Copy `.env.example` to `.env` and add your own Groq and Gemini keys (never commit `.env`).

    python app.py
    python -m pytest -q                # offline tests
    pip install -r requirements-dev.txt
    python tests/live_check.py         # real API calls

If a Groq model hits its free daily token limit, set `GROQ_MODEL` (for example `openai/gpt-oss-120b`) in `.env`.

## LlamaIndex vs my hand-written version

| | By hand (Project 2) | LlamaIndex (this project) |
|---|---|---|
| Chunking, embedding, search | about 60 lines of my own code | a few framework calls |
| Control | every step visible | some steps hidden inside the library |
| Saving the index | not done | one line to save, one to load |
| Risk | more code to maintain | library versions change often, harder to debug |

## Testing

Last run: 5/5 offline tests and 32/32 live checks (facts with correct first-cited page, unknown questions,
Roman Urdu, prompt injection in the question and inside a PDF, corrupt / blank / non-PDF files, two visitors,
saved-index reuse, a 15-page PDF, invalid API key). Bugs found and fixed while building:

1. LlamaIndex's default file reader treated the PDF as raw text (its PDF reader is a separate package), so every
   answer was "I don't know". Fix: read pages with pypdf and keep the page numbers myself.
2. Sources listed every retrieved page. Fix: top 3 by relevance, none for "I don't know".
3. A Roman Urdu question was answered in Devanagari script. Fix: the prompt says to keep the question's script.

## Limits

- Scanned PDFs, tables and multi-column layouts are not handled well. No chat memory between questions.
- Only a small fictional document and one 15-page guide were tested.
- Free API limits (including a daily token limit on Groq) can make the demo fail for a while.
