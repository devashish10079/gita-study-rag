# Gita Study RAG

Ask a question about the Bhagavad Gita and inspect the passages behind the answer. The local web app works immediately with six original study paraphrases. Upload a text PDF to search your preferred edition and see page-level citations.

## Run locally

Use Python 3.10 or later.

```sh
python app.py
```

Open http://127.0.0.1:8000 and try **How do I steady a restless mind?**. Use `python app.py --port 8001` if the default port is occupied.

For PDFs, install the optional parser in a virtual environment.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. PDFs must contain selectable text, be no larger than 8 MB, and have at most 400 pages.

## Generate an answer locally

Install and start [Ollama](https://ollama.com/), run `ollama pull llama3.2`, then select **Generate with local Ollama** in the app. Set the `OLLAMA_MODEL` environment variable before starting Python to use a different installed model. The default passage lookup runs without a model or API key.

## How it works

1. The app uses the sample notes or extracts overlapping passages from each PDF page.
2. BM25 ranks passages by keyword relevance and returns up to four sources.
3. Passage lookup displays the top match. With Ollama selected, the app sends the question and retrieved passages to the local model and checks that any bracketed numeric citations refer to supplied sources. Citation numbers identify sources; they do not verify whether a source supports a particular claim.
4. Expand a citation to inspect the precise passage. If there are zero lexical matches, the app abstains.

PDFs are processed in memory on each request and are never written by the app. The demo is a small selection of paraphrases, and keyword search works best when the question shares words with the sources.

Inspired by [Divyanshgupta2580/Geeta](https://github.com/Divyanshgupta2580/Geeta) and its PDF-to-passage retrieval workflow. This implementation uses its own code and sample notes.
