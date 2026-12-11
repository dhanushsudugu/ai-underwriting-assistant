"""Download registered public PDFs. Run: python data/download_documents.py."""
import json
from pathlib import Path
from urllib.request import urlopen, Request

root = Path(__file__).resolve().parent
sources = json.loads((root / "sources.json").read_text(encoding="utf-8"))
raw = root / "raw"
raw.mkdir(exist_ok=True)

for source in sources:
    target = raw / source["filename"]
    try:
        request = Request(source["url"], headers={"User-Agent": "Insurance-RAG-Portfolio/1.0"})
        with urlopen(request, timeout=90) as response:
            content = response.read(100 * 1024 * 1024 + 1)
        if len(content) > 100 * 1024 * 1024 or not content.startswith(b"%PDF-"):
            raise ValueError("Invalid PDF or file exceeds 100 MiB")
        target.write_bytes(content)
        print(f"Downloaded {target.name}: {len(content)} bytes")
    except (OSError, ValueError) as exc:
        print(f"Failed: {source['id']}: {exc}")
