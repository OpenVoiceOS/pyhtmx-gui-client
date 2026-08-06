import unittest
from pyhtmx_gui.version import __version__

class TestVersion(unittest.TestCase):
    def test_version_type(self):
        self.assertIsInstance(__version__, str)

    def test_version_format(self):
        parts = __version__.split('.')
        self.assertTrue(len(parts) >= 3)
        for part in parts:
            self.assertTrue(part.isdigit() or (len(part) > 1 and part[0].isdigit()))

if __name__ == '__main__':
    unittest.main()
