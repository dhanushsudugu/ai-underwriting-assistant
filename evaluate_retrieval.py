"""Offline retrieval evaluation for fictional insurance policies.

Run from repository root: python evaluate_retrieval.py
No cloud credentials required. This evaluates retrieval, not LLM answers.
"""
import json
from app import retrieve

CASES = [
    ("Is flood damage excluded?", {"P01"}),
    ("What is the standard fire deductible?", {"P02"}),
    ("Is intentional damage excluded?", {"P03"}),
    ("Do vacant buildings require manual review?", {"P04"}),
    ("What is the capital of France?", set()),
]

def evaluate():
    results = []
    for question, expected in CASES:
        actual = {policy["id"] for policy in retrieve(question)}
        overlap = len(actual & expected)
        precision = overlap / len(actual) if actual else float(not expected)
        recall = overlap / len(expected) if expected else float(not actual)
        results.append({
            "question": question,
            "expected": sorted(expected),
            "retrieved": sorted(actual),
            "precision": precision,
            "recall": recall,
            "exact_match": actual == expected,
        })
    return {
        "cases": results,
        "macro_precision": sum(r["precision"] for r in results) / len(results),
        "macro_recall": sum(r["recall"] for r in results) / len(results),
        "exact_match_rate": sum(r["exact_match"] for r in results) / len(results),
    }

if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
