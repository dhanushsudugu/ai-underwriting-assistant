# Document ingestion pipeline

## Purpose

Prepare public insurance reference documents for a future retrieval index. The current application uses fictional policy records and TF-IDF; this pipeline is planned, not integrated into the API. Do not use customer data or treat retrieved text as underwriting advice.

## Source registry

`data/sources.json` records source ID, title, publisher, URL and local filename. It currently lists two FEMA references: the Standard Flood Insurance Policy General Property Form and the April 2024 NFIP Flood Insurance Manual. Verify availability, edition, and reuse conditions before downloading. The 2024 edition is a historical reference, not necessarily current guidance.

## Planned workflow

1. Download each registered PDF into `data/raw/`. Check HTTP status, PDF signature and parseability; record failures rather than silently skipping them.
2. Extract text page by page using a PDF parser. Preserve one-based PDF page numbers and source IDs. Flag pages with missing text for review; do not fabricate extracted text.
3. Normalize whitespace while preserving substantive policy wording, headings and exclusions.
4. Split each page into windows of 250 words with 50 words of overlap. Keep the final short chunk and never cross document boundaries.
5. Write UTF-8 JSON Lines outputs under `data/processed/` and a manifest with counts, source checksums, processing settings and failures.
6. Validate the outputs before building a retrieval index.

## Proposed output contract

- `pages.jsonl`: `source_id`, `page_number`, `text`.
- `chunks.jsonl`: `chunk_id`, `source_id`, `page_number`, `text`, `word_count`.
- `manifest.json`: source URLs, SHA-256 checksums, page/chunk counts, chunk size, overlap, and errors.

Chunk IDs should be deterministic for unchanged inputs and settings. Citations should resolve to the original document and PDF page number.

## Acceptance checklist

- [ ] Both registered source URLs verified and PDFs downloaded.
- [ ] PDF parser dependency and download/preparation scripts available on the working branch.
- [ ] Page and chunk records generated without empty text records.
- [ ] Chunk IDs unique; source IDs and page references valid.
- [ ] Sample extracted text compared against original PDF pages.
- [ ] Manifest counts match generated files; failures explicitly recorded.
- [ ] Repeat execution produces identical chunk records for identical inputs.
- [ ] Retrieval integration and citation tests completed separately.

## Repository layout (planned additions)

```text
data/
  sources.json
  raw/
  processed/
scripts/
  download_documents.py
  prepare_documents.py
docs/
  document-ingestion.md
```

Keep downloaded PDFs and generated datasets out of version control unless redistribution rights and repository size have been reviewed. Document reproducible commands after the scripts are implemented and tested.
