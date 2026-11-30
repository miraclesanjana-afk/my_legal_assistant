import unittest

from my_legal_assitant.safety import emergency_guidance_for, is_immediate_danger, is_self_harm_crisis


class SafetyTest(unittest.TestCase):
    def test_immediate_danger(self) -> None:
        self.assertTrue(is_immediate_danger("he is here right now threatening me"))
        self.assertIn("112", emergency_guidance_for("immediate danger") or "")

    def test_self_harm(self) -> None:
        self.assertTrue(is_self_harm_crisis("I don't want to live anymore"))
        self.assertIn("Crisis support first", emergency_guidance_for("kill myself") or "")

    def test_no_false_positive_safe_question(self) -> None:
        self.assertIsNone(emergency_guidance_for("What is POSH section 9 time limit?"))


if __name__ == "__main__":
    unittest.main()
