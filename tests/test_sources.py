import unittest

from my_legal_assitant.sources import is_official_source


class SourcesTest(unittest.TestCase):
    def test_official_india_code(self) -> None:
        self.assertTrue(is_official_source("https://www.indiacode.nic.in/handle/123456789/20062"))
        self.assertTrue(is_official_source("https://supremecourt.gov.in"))
        self.assertTrue(is_official_source("https://ncpcr.gov.in"))
        self.assertTrue(is_official_source("https://foo.gov.in/act"))

    def test_reject_non_official(self) -> None:
        self.assertFalse(is_official_source("https://example.com"))
        self.assertFalse(is_official_source("https://indiankanoon.org/doc/1"))


if __name__ == "__main__":
    unittest.main()
