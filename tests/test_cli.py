import contextlib
import io
import json
import unittest

from my_legal_assitant.cli import main


class CliTest(unittest.TestCase):
    def test_offline_ask_json(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["ask", "Explain POCSO section 4", "--offline", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertIn("answer", data)
        self.assertIn("citations", data)
        self.assertIn("disclaimer", data)

    def test_bare_question(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["Which POSH clauses apply?", "--offline"])
        self.assertEqual(code, 0)
        self.assertIn("not legal advice", out.getvalue().lower())

    def test_clauses(self) -> None:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(["clauses", "pocso"])
        self.assertEqual(code, 0)
        self.assertIn("POCSO", out.getvalue())

    def test_doctor_redacts_secrets(self) -> None:
        import os

        old = os.environ.get("LLM_API_KEY")
        os.environ["LLM_API_KEY"] = "SECRET_TEST_KEY"
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = main(["doctor"])
            text = out.getvalue()
        finally:
            if old is None:
                os.environ.pop("LLM_API_KEY", None)
            else:
                os.environ["LLM_API_KEY"] = old
        self.assertEqual(code, 0)
        self.assertNotIn("SECRET_TEST_KEY", text)
        self.assertIn("llm_api_key_configured", text)


if __name__ == "__main__":
    unittest.main()
