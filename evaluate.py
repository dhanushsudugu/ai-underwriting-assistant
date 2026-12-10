"""Evaluate retrieval against a small synthetic benchmark."""
import json
from app import retrieve

CASES = [
    ("Is flood damage excluded?", {"P01"}),
    ("What is the fire deductible?", {"P02"}),
    ("Is intentional damage covered?", {"P03"}),
    ("When do vacant buildings require review?", {"P04"}),
    ("What is the orbit of Neptune?", set()),
]

def evaluate():
    recalls, reciprocal_ranks, abstentions = [], [], []
    for question, expected in CASES:
        ids = [p["id"] for p in retrieve(question)]
        if expected:
            recalls.append(len(expected.intersection(ids)) / len(expected))
            reciprocal_ranks.append(next((1 / (i + 1) for i, x in enumerate(ids) if x in expected), 0))
        else:
            abstentions.append(int(not ids))
    return {"recall_at_2": sum(recalls)/len(recalls),
            "mean_reciprocal_rank": sum(reciprocal_ranks)/len(reciprocal_ranks),
            "out_of_scope_abstention": sum(abstentions)/len(abstentions),
            "cases": len(CASES)}

if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
