"""Prepare registered PDFs as page-level text and overlapping word chunks.
Run: python data/prepare_documents.py
Install: pip install pypdf
"""
import hashlib
import json
import re
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
SIZE, OVERLAP = 250, 50

def chunks(text):
    words = text.split()
    for start in range(0, len(words), SIZE - OVERLAP):
        yield " ".join(words[start:start + SIZE])
        if start + SIZE >= len(words):
            break

def prepare():
    sources = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    pages, records, manifest = [], [], []
    for source in sources:
        path = ROOT / "raw" / source["filename"]
        if not path.is_file():
            raise FileNotFoundError(f"Download first: {path}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        reader = PdfReader(path)
        empty = []
        count = 0
        for number, page in enumerate(reader.pages, 1):
            text = re.sub(r"\s+", " ", page.extract_text() or "").strip()
            if not text:
                empty.append(number)
                continue
            metadata = {"document_id": source["id"], "title": source["title"],
                        "source_url": source["url"], "pdf_page": number,
                        "sha256": digest}
            pages.append({**metadata, "text": text})
            for index, chunk in enumerate(chunks(text), 1):
                records.append({**metadata, "chunk_id": f"{source['id']}:{digest[:12]}:{number}:{index}", "text": chunk})
                count += 1
        if not count:
            raise ValueError(f"No extractable text: {path}")
        manifest.append({"document_id": source["id"], "sha256": digest,
                         "pages": len(reader.pages), "empty_pages": empty, "chunks": count})
    output = ROOT / "processed"
    output.mkdir(exist_ok=True)
    for name, rows in [("pages.jsonl", pages), ("chunks.jsonl", records)]:
        (output / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    prepare()
