# Insurance Underwriting RAG Assistant

A newly developed portfolio demonstration using fictional insurance policies. Not employer software or a real underwriting decision system.

## Run locally

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

Open http://127.0.0.1:8000/docs and submit a question to `/ask`.

The default mode uses TF-IDF retrieval and returns source excerpts without inventing answers. Optional Azure OpenAI generation uses LangChain when environment variables AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_DEPLOYMENT and OPENAI_API_VERSION are configured. Never submit real customer data.

Run tests with `python -m unittest discover -s tests`.
