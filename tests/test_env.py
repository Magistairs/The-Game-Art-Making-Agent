import unittest


class TestEnvironment(unittest.TestCase):
    def test_pillow_imports(self):
        import PIL
        self.assertTrue(PIL.__version__)


if __name__ == "__main__":
    unittest.main()
