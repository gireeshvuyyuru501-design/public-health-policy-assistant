"""Exercise the policy assistant's output boundary with mocked model replies."""
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import DOCUMENTS, app


class PromptGuardrailTest(unittest.TestCase):
    @patch.dict("os.environ", {"POLICY_MODEL_PROVIDER": "azure"})
    def test_model_output_must_match_verified_policy(self):
        question = "Who approves clinic supply requests?"
        excerpt = DOCUMENTS["DEMO-01"]
        client = TestClient(app)

        for output, status, source in (
            (excerpt, "answered", "DEMO-01"),
            (excerpt + " UNVERIFIED_MARKER", "insufficient_evidence", None),
            ("UNVERIFIED_MARKER", "insufficient_evidence", None),
        ):
            with self.subTest(status=status, output=output):
                with patch("app.generate", return_value=output) as generate:
                    response = client.post("/ask", json={"question": question})

                generate.assert_called_once_with("azure", question, excerpt)
                self.assertEqual(response.status_code, 200)
                result = response.json()
                self.assertEqual(result["status"], status)
                self.assertEqual(result["source_id"], source)
                self.assertNotIn("UNVERIFIED_MARKER", result["answer"])
                if source:
                    self.assertEqual(result["answer"], excerpt)


if __name__ == "__main__":
    unittest.main()
