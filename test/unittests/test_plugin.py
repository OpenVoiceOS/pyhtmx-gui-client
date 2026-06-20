import unittest
from pyhtmx_gui import PyHTMXGUIPlugin

class TestPlugin(unittest.TestCase):
    def test_plugin_init(self):
        config = {"host": "127.0.0.1", "port": 9999}
        # We don't want to actually start the server in unit tests usually,
        # but let's see if we can at least instantiate it without a bus.
        # Note: PyHTMXGUIPlugin calls _start_server in __init__.
        # For a real test we might want to mock uvicorn.run.
        pass

if __name__ == '__main__':
    unittest.main()
