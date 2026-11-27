import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


class ChatRouteTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    @patch("app.main.ask_assistant", return_value="Found 2 products")
    def test_chat_returns_assistant_answer_and_trims_question(self, ask_assistant):
        response = self.client.post(
            "/chat",
            json={"question": "  Show Lenovo laptops  "}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"answer": "Found 2 products"})
        ask_assistant.assert_called_once_with("Show Lenovo laptops")

    def test_chat_rejects_blank_question(self):
        response = self.client.post("/chat", json={"question": "   "})

        self.assertEqual(response.status_code, 422)

    def test_interactive_api_docs_are_disabled(self):
        self.assertEqual(self.client.get("/docs").status_code, 404)
        self.assertEqual(self.client.get("/redoc").status_code, 404)


if __name__ == "__main__":
    unittest.main()
