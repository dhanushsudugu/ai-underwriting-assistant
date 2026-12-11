# Insurance Underwriting RAG Assistant

A newly developed portfolio demonstration using fictional insurance policies. Not employer software or a real underwriting decision system.

## Run locally

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

Open http://127.0.0.1:8000/docs and submit a question to `/ask`.

The default mode uses TF-IDF retrieval and returns source excerpts without inventing answers. Optional Azure OpenAI generation uses LangChain when environment variables AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_DEPLOYMENT and OPENAI_API_VERSION are configured. Never submit real customer data.

## Try a policy question

With the server running in the default retrieval mode, ask about a fictional flood endorsement.

```bash
curl -s http://127.0.0.1:8000/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Is a flood endorsement needed for flood losses?"}'
```

```json
{
  "answer": "[P01] Fictional commercial property policy: flood damage is excluded unless a flood endorsement is purchased.",
  "sources": [
    {
      "id": "P01",
      "text": "Fictional commercial property policy: flood damage is excluded unless a flood endorsement is purchased."
    }
  ],
  "mode": "retrieval"
}
```

`P01` identifies the fictional policy excerpt in `policies.json`. Retrieval ranks excerpts by word overlap, so review the cited text for relevance.

Ask `Who provides roadside towing?` using the same endpoint to see the response when no excerpt passes the relevance threshold.

```json
{
  "answer": "Insufficient policy evidence.",
  "sources": [],
  "mode": "retrieval"
}
```

Run tests with `python -m unittest discover -s tests`.
