"""Extract page text and deterministic overlapping chunks from local PDFs."""
import hashlib
import json
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SIZE, OVERLAP = 250, 50

def chunk_words(text, size=SIZE, overlap=OVERLAP):
    if not 0 <= overlap < size:
        raise ValueError("Require 0 <= overlap < size")
    words = text.split()
    for start in range(0, len(words), size - overlap):
        end = min(start + size, len(words))
        yield " ".join(words[start:end])
        if end == len(words):
            break

def write_jsonl(path, records):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")

def main():
    sources = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
    output = ROOT / "data/processed"
    output.mkdir(parents=True, exist_ok=True)
    pages, chunks, errors, metadata = [], [], [], []
    ids = [s["id"] for s in sources]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate source IDs")
    for source in sources:
        sid = source["id"]
        path = ROOT / "data/raw" / source["filename"]
        try:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            reader = PdfReader(path)
            metadata.append({"source_id": sid, "url": source["url"], "sha256": digest, "pdf_pages": len(reader.pages)})
            for number, page in enumerate(reader.pages, 1):
                try:
                    text = " ".join((page.extract_text() or "").split())
                    if not text:
                        raise ValueError("No extractable text; manual review needed")
                    pages.append({"source_id": sid, "page_number": number, "text": text})
                    for i, chunk in enumerate(chunk_words(text)):
                        cid = hashlib.sha256(f"{sid}:{digest}:{number}:{SIZE}:{OVERLAP}:{i}".encode()).hexdigest()
                        chunks.append({"chunk_id": cid, "source_id": sid, "page_number": number, "text": chunk, "word_count": len(chunk.split())})
                except Exception as exc:
                    errors.append({"source_id": sid, "page_number": number, "error": str(exc)})
        except Exception as exc:
            errors.append({"source_id": sid, "error": str(exc)})
    assert len({c["chunk_id"] for c in chunks}) == len(chunks)
    refs = {(p["source_id"], p["page_number"]) for p in pages}
    assert all((c["source_id"], c["page_number"]) in refs and 0 < c["word_count"] <= SIZE for c in chunks)
    write_jsonl(output / "pages.jsonl", pages)
    write_jsonl(output / "chunks.jsonl", chunks)
    (output / "manifest.json").write_text(json.dumps({"sources": metadata, "page_count": len(pages), "chunk_count": len(chunks), "chunk_size": SIZE, "overlap": OVERLAP, "errors": errors}, indent=2), encoding="utf-8")
    print(f"Pages: {len(pages)}; chunks: {len(chunks)}; errors: {len(errors)}")
    return int(bool(errors) or not chunks)

if __name__ == "__main__":
    raise SystemExit(main())
