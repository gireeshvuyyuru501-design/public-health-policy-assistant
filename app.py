"""Synthetic public-health policy demo."""
import logging
import os
import re
from collections import Counter
from math import sqrt

from fastapi import FastAPI
from pydantic import BaseModel, Field

from model import generate

logger = logging.getLogger(__name__)

app = FastAPI(title="Public Health Policy Assistant")
DOCUMENTS = {
    "DEMO-01": "Clinic supply requests require a supervisor approval before submission.",
    "DEMO-02": "Outreach event reports are submitted to the program coordinator.",
    "DEMO-03": "Volunteer orientation records are filed in the training register.",
}
STOP_WORDS = set("a an are before how i in is of the to what when where who".split())


def vector(text: str):
    return Counter(set(re.findall(r"[a-z]+", text.lower())) - STOP_WORDS)


INDEX = {source: vector(text) for source, text in DOCUMENTS.items()}


def retrieve(question: str):
    query = vector(question)
    if not query:
        return None
    scores = {
        source: len(query.keys() & terms.keys()) / sqrt(len(query) * len(terms))
        for source, terms in INDEX.items()
    }
    source = max(scores, key=scores.get)
    if scores[source] < 0.30 or list(scores.values()).count(scores[source]) > 1:
        return None
    return source


class Inquiry(BaseModel):
    question: str = Field(min_length=1, max_length=500)


class Answer(BaseModel):
    status: str
    answer: str
    source_id: str | None


@app.post("/ask", response_model=Answer, operation_id="AskPolicy")
def ask(request: Inquiry):
    source = retrieve(request.question)
    if source is None:
        return Answer(status="insufficient_evidence", answer="No matching synthetic policy was found.", source_id=None)
    excerpt = DOCUMENTS[source]
    provider = os.getenv("POLICY_MODEL_PROVIDER", "")
    if provider:
        try:
            if generate(provider, request.question, excerpt).strip() != excerpt:
                return Answer(status="insufficient_evidence", answer="The model did not return a verified excerpt.", source_id=None)
        except Exception as error:
            logger.warning("Policy model call failed: %s", type(error).__name__)
            return Answer(status="model_unavailable", answer="The model could not be reached.", source_id=None)
    return Answer(status="answered", answer=excerpt, source_id=source)
