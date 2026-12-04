"""Evaluate a grounded answer and a negative control using a configured judge."""
import json
from urllib.request import Request, urlopen

from deepeval.metrics import FaithfulnessMetric
from deepeval.test_case import LLMTestCase

from app import DOCUMENTS


def main():
    question = "Who approves clinic supply requests?"
    request = Request(
        "http://127.0.0.1:8000/ask",
        data=json.dumps({"question": question}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=10) as response:
        result = json.load(response)

    if result["status"] != "answered" or result["source_id"] != "DEMO-01":
        raise SystemExit(f"Unexpected policy lookup: {result}")

    threshold = 0.8
    scores = {}
    cases = {
        "api_answer": result["answer"],
        "negative_control": "The finance director approves clinic supply requests.",
    }
    for name, answer in cases.items():
        metric = FaithfulnessMetric(threshold=threshold, async_mode=False)
        metric.measure(LLMTestCase(
            input=question, actual_output=answer,
            retrieval_context=[DOCUMENTS["DEMO-01"]],
        ))
        scores[name] = metric.score
        print(f"{name}: score={metric.score}, reason={metric.reason}", flush=True)

    if not scores["api_answer"] >= threshold > scores["negative_control"]:
        raise SystemExit(f"FAIL: Judge did not distinguish the two cases: {scores}")
    print("PASS: DeepEval distinguished the supported answer from the negative control.")


if __name__ == "__main__":
    main()
