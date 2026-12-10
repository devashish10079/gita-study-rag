"""Run the local Gita Study web interface."""
import argparse
import base64
import json
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from rag import DEMO, answer, bundled_passages, pdf_passages

BUNDLED_PDF = Path(__file__).with_name("bhagavad-gita-edwin-arnold.pdf")
MAX_PDF = 8 * 1024 * 1024
MAX_BODY = 4 * ((MAX_PDF + 2) // 3) + 8192


@lru_cache(maxsize=1)
def default_source():
    try:
        return bundled_passages(BUNDLED_PDF), None
    except ImportError:
        return DEMO, "Showing sample notes. Install requirements.txt to search the bundled edition."
    except FileNotFoundError:
        return DEMO, "Showing sample notes because the bundled PDF is missing."


class Handler(BaseHTTPRequestHandler):
    def send_content(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, value):
        self.send_content(status, json.dumps(value).encode(), "application/json")

    def do_GET(self):
        if self.path == "/bhagavad-gita-edwin-arnold.pdf":
            if not BUNDLED_PDF.is_file():
                self.send_error(404)
                return
            self.send_content(200, BUNDLED_PDF.read_bytes(), "application/pdf")
            return
        if self.path != "/":
            self.send_error(404)
            return
        body = Path(__file__).with_name("index.html").read_bytes()
        self.send_content(200, body, "text/html; charset=utf-8")

    def do_POST(self):
        if self.path != "/ask":
            self.send_error(404)
            return
        if self.headers.get_content_type() != "application/json":
            self.send_json(415, {"error": "Send JSON."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= MAX_BODY:
                self.send_json(413, {"error": "Request is empty or exceeds the upload limit."})
                return
            payload = json.loads(self.rfile.read(length))
            question = payload["question"].strip()
            if not 0 < len(question) <= 500:
                raise ValueError
            encoded_pdf = payload.get("pdf")
            data = base64.b64decode(encoded_pdf, validate=True) if encoded_pdf is not None else None
            if data is not None and not 0 < len(data) <= MAX_PDF:
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            self.send_json(400, {"error": "Enter a question of 1–500 characters and choose a PDF up to 8 MB."})
            return

        source_notice = None
        if data is None:
            passages, source_notice = default_source()
        else:
            try:
                passages = pdf_passages(data)
            except ImportError:
                self.send_json(503, {"error": "Install pypdf with python -m pip install -r requirements.txt."})
                return
            except ValueError as error:
                self.send_json(422, {"error": str(error)})
                return
            except Exception:
                self.send_json(422, {"error": "This PDF could not be read. Try a different text PDF."})
                return

        result = answer(question, passages, payload.get("generate") is True)
        if source_notice:
            result["source_notice"] = source_notice
        self.send_json(200, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"Gita Study is running at http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()
