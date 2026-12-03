import os
import unittest
from unittest.mock import patch

from app import DOCUMENTS, Inquiry, ask


class ModelEvaluation(unittest.TestCase):
    @patch.dict(os.environ, {"POLICY_MODEL_PROVIDER": "azure"})
    def test_answer_requires_matching_excerpt(self):
        inquiry = Inquiry(question="clinic supply requests")
        with patch("app.generate", return_value=DOCUMENTS["DEMO-01"]) as generate:
            self.assertEqual(ask(inquiry).source_id, "DEMO-01")
            generate.assert_called_once_with("azure", inquiry.question, DOCUMENTS["DEMO-01"])
        with patch("app.generate", return_value="A fictional deadline of 48 hours."):
            self.assertEqual(ask(inquiry).status, "insufficient_evidence")
        with patch("app.generate", side_effect=TimeoutError):
            self.assertEqual(ask(inquiry).status, "model_unavailable")
