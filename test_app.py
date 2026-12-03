import unittest
from fastapi.testclient import TestClient

from app import app
from mcp_server import search_demo_policy


class Evaluation(unittest.TestCase):
    def test_source_accuracy_and_abstention(self):
        client = TestClient(app)
        for question, source in [
            ("Who approves clinic supply requests?", "DEMO-01"),
            ("Where are outreach event reports submitted?", "DEMO-02"),
            ("Where are volunteer orientation records filed?", "DEMO-03"),
            ("What is the travel reimbursement rate?", None),
        ]:
            with self.subTest(question=question):
                response = client.post("/ask", json={"question": question})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["source_id"], source)
                self.assertEqual(response.json()["status"], "answered" if source else "insufficient_evidence")

    def test_validation(self):
        client = TestClient(app)
        for question in ("", "x" * 501):
            self.assertEqual(client.post("/ask", json={"question": question}).status_code, 422)

    def test_mcp_tool_returns_grounded_result(self):
        result = search_demo_policy("clinic supply requests")
        self.assertEqual(result["source_id"], "DEMO-01")
        self.assertIn("supervisor approval", result["answer"])


if __name__ == "__main__":
    unittest.main()
