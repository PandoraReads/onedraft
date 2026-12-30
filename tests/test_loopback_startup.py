"""The desktop server should start even if the local resolver is unresponsive."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workbench"))
import server


class LoopbackStartup(unittest.TestCase):
    def test_bind_without_reverse_lookup(self):
        with patch("socket.getfqdn", side_effect=AssertionError("unexpected DNS lookup")):
            with server.Server(("127.0.0.1", 0), server.H) as httpd:
                self.assertEqual(httpd.server_name, "127.0.0.1")
                self.assertGreater(httpd.server_port, 0)
                self.assertEqual(httpd.socket.getsockname(), (httpd.server_name, httpd.server_port))


if __name__ == "__main__":
    unittest.main()
