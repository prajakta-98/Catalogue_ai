import unittest
from unittest.mock import patch

from app.cli import main


class AgentCliTests(unittest.TestCase):
    @patch("builtins.input", side_effect=["  Show Lenovo laptops  ", "exit"])
    @patch("app.cli.ask_assistant", return_value="Found 2 products")
    @patch("builtins.print")
    def test_prompts_agent_and_exits(self, print_output, ask_assistant, user_input):
        main()

        ask_assistant.assert_called_once_with("Show Lenovo laptops")
        print_output.assert_any_call("Assistant: Found 2 products\n")

    @patch("builtins.input", side_effect=["", "quit"])
    @patch("app.cli.ask_assistant")
    def test_skips_blank_questions(self, ask_assistant, user_input):
        main()

        ask_assistant.assert_not_called()


if __name__ == "__main__":
    unittest.main()
