import json, time
from pathlib import Path
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevance, context_precision, context_recall
from typing import List, Dict

# Load simple golden set
rows = [json.loads(l) for l in Path(__file__).with_name("golden_set.jsonl").read_text().splitlines()]

dataset = {
    "question": [r["question"] for r in rows],
    "answer": [r["answer"] for r in rows],
    "contexts": [r["contexts"] for r in rows],
}

report = evaluate(dataset, metrics=[faithfulness, answer_relevance, context_precision, context_recall])
print("RAGAS results:")
print(report)
