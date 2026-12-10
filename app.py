import json
import os
from pathlib import Path
from fastapi import FastAPI
from pydantic import BaseModel, Field
from sklearn.feature_extraction.text import TfidfVectorizer

app = FastAPI(title="Synthetic Insurance RAG")
policies = json.loads(Path(__file__).with_name("policies.json").read_text())
vectorizer = TfidfVectorizer(stop_words="english")
matrix = vectorizer.fit_transform([p["text"] for p in policies])

class Question(BaseModel):
    question: str = Field(min_length=3, max_length=1000)

def retrieve(question):
    scores = (matrix @ vectorizer.transform([question]).T).toarray().ravel()
    return [policies[i] for i in scores.argsort()[::-1][:2] if scores[i] >= 0.15]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask")
def ask(body: Question):
    sources = retrieve(body.question)
    if not sources:
        return {"answer": "Insufficient policy evidence.", "sources": [], "mode": "retrieval"}
    context = "\n".join(f"[{p['id']}] {p['text']}" for p in sources)
    if all(os.getenv(k) for k in ("AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_DEPLOYMENT", "OPENAI_API_VERSION")):
        from langchain_openai import AzureChatOpenAI
        model = AzureChatOpenAI(azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT"], temperature=0)
        answer = model.invoke([("system", "Answer only from fictional policy evidence. Cite policy IDs. If insufficient, abstain. Never make a binding coverage decision."), ("human", f"Evidence:\n{context}\nQuestion: {body.question}")]).content
        return {"answer": answer, "sources": sources, "mode": "azure"}
    return {"answer": context, "sources": sources, "mode": "retrieval"}
