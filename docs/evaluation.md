# Retrieval evaluation

Run `python evaluate.py` after installing requirements.

The synthetic benchmark measures recall@2, mean reciprocal rank and abstention on an out-of-scope query. These metrics evaluate retrieval, not generated answer factuality. The five examples are illustrative, not evidence of production accuracy.

Next steps: expand the held-out question set, measure citation correctness and groundedness separately, and monitor p95 latency and token consumption without recording sensitive claim text.
