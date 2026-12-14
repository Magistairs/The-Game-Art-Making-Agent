import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class TestCommunityFiles(unittest.TestCase):
    def test_contributing_and_security_stay_short_quoted_and_linked(self):
        self.assertIn("](CONTRIBUTING.md)", read("README.md"))
        self.assertLess(len(read("CONTRIBUTING.md").splitlines()), 60)
        self.assertLess(len(read("SECURITY.md").splitlines()), 25)

        # The quoted licence sentence is the LICENSE's own, so it adds no term.
        def words(text):
            return " ".join(line.lstrip("> ").strip() for line in text.splitlines())

        quote = "\n".join(line for line in read("CONTRIBUTING.md").splitlines() if line.startswith(">"))
        self.assertTrue(quote)
        self.assertIn(words(quote), " ".join(words(read("LICENSE")).split()))


if __name__ == "__main__":
    unittest.main()
