import unittest
from pathlib import Path

from my_legal_assitant.config import Config
from my_legal_assitant.llm import OpenAICompatibleLLM


class NoSecretLeakageTest(unittest.TestCase):
    def test_config_repr_redacts_key(self) -> None:
        cfg = Config(llm_api_key="SECRET_KEY_123")
        self.assertNotIn("SECRET_KEY_123", repr(cfg))
        self.assertNotIn("llm_api_key='SECRET_KEY_123'", repr(cfg))
        self.assertNotIn("SECRET_KEY_123", str(cfg.safe_dict()))
        self.assertIn("llm_api_key_configured", str(cfg.safe_dict()))

    def test_llm_repr_redacts_key(self) -> None:
        client = OpenAICompatibleLLM(base_url="https://example.invalid", model="m", api_key="SECRET_KEY_123")
        self.assertNotIn("SECRET_KEY_123", repr(client))
        self.assertIn("api_key=<redacted>", repr(client))

    def test_env_example_has_no_real_secret(self) -> None:
        root = Path(__file__).resolve().parents[1]
        text = (root / ".env.example").read_text(encoding="utf-8")
        self.assertIn("LLM_API_KEY=", text)
        self.assertNotRegex(text, r"sk-[A-Za-z0-9]{10,}")
        self.assertNotRegex(text, r"(?i)api_key=[^ \n#]+")

    def test_gitignore_ignores_env_and_keys(self) -> None:
        root = Path(__file__).resolve().parents[1]
        text = (root / ".gitignore").read_text(encoding="utf-8")
        for pattern in [".env", "*.pem", "*.key", ".venv", ".venv/", "secrets/"]:
            self.assertIn(pattern, text)


if __name__ == "__main__":
    unittest.main()
