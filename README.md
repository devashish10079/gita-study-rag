# Gita Study RAG

Ask a question about the Bhagavad Gita and inspect the passages behind the answer. The app includes [Edwin Arnold’s English translation](bhagavad-gita-edwin-arnold.pdf), *The Song Celestial*, and searches all 18 chapters by default. The bundled PDF reproduces [Project Gutenberg eBook #2388](https://www.gutenberg.org/ebooks/2388), which Gutenberg lists as public domain in the United States. Citations use the PDF viewer's page numbers.

## Run locally

Use Python 3.10 or later.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. Open http://127.0.0.1:8000 and try **What are the fruits of work?**. Use `python app.py --port 8001` if the default port is occupied.

You can upload your preferred edition to search it instead. Uploaded PDFs need selectable text, must be no larger than 8 MB, and can have up to 400 pages. If you run the app without installing the PDF parser, it falls back to six built-in study paraphrases.

## Generate an answer locally

Install and start [Ollama](https://ollama.com/), run `ollama pull llama3.2`, then select **Generate with local Ollama** in the app. Set the `OLLAMA_MODEL` environment variable before starting Python to use a different installed model. The default passage lookup runs without a model or API key.

## How it works

1. The app extracts overlapping passages from each PDF page. It indexes the bundled edition on the first question and reuses that index for later questions.
2. BM25 ranks passages by keyword relevance and returns up to four sources.
3. Passage lookup displays the top match. With Ollama selected, the app sends the question and retrieved passages to the local model and checks that any bracketed numeric citations refer to supplied sources. Citation numbers identify sources; they do not verify whether a source supports a particular claim.
4. Expand a citation to inspect the precise passage. If there are zero lexical matches, the app abstains.

PDFs are processed in memory on each request and are never written by the app. Keyword search works best when the question shares words with the translation.

Inspired by [Divyanshgupta2580/Geeta](https://github.com/Divyanshgupta2580/Geeta) and its PDF-to-passage retrieval workflow. This implementation uses its own code and sample notes.
