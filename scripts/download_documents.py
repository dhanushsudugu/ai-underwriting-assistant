"""Download registered public PDFs; fail visibly on incomplete downloads."""
import json
import hashlib
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]

def main():
    sources = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
    raw = ROOT / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    failed = False
    for source in sources:
        name = source["filename"]
        if Path(name).name != name or not name.endswith(".pdf"):
            raise ValueError("Invalid PDF filename")
        target = raw / name
        temp = target.with_suffix(".part")
        try:
            url = source["url"]
            if urlparse(url).scheme != "https":
                raise ValueError("HTTPS required")
            with urlopen(Request(url, headers={"User-Agent": "UnderwritingPortfolio/1.0"}), timeout=60) as response:
                if response.status != 200:
                    raise ValueError(f"HTTP {response.status}")
                with temp.open("wb") as out:
                    total = 0
                    while block := response.read(65536):
                        total += len(block)
                        if total > 100 * 1024 * 1024:
                            raise ValueError("PDF exceeds 100 MiB")
                        out.write(block)
            with temp.open("rb") as stream:
                if stream.read(5) != b"%PDF-":
                    raise ValueError("Not a PDF")
                stream.seek(0)
                if not len(PdfReader(stream).pages):
                    raise ValueError("Empty PDF")
            temp.replace(target)
            print(f"{source['id']}: {target.name} SHA256={hashlib.sha256(target.read_bytes()).hexdigest()}")
        except Exception as exc:
            failed = True
            temp.unlink(missing_ok=True)
            print(f"FAILED {source['id']}: {exc}")
    return int(failed)

if __name__ == "__main__":
    raise SystemExit(main())
