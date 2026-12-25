import argparse
import os
import socket
import sqlite3
import tempfile
import unittest

import netcheck


class NetcheckTests(unittest.TestCase):
    def test_open_port_is_ok(self):
        with socket.socket() as server:
            server.bind(("127.0.0.1", 0))
            server.listen()
            status, latency, _ = netcheck.check("127.0.0.1", server.getsockname()[1])
        self.assertEqual(status, "OK")
        self.assertIsNotNone(latency)

    def test_closed_port_fails(self):
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        self.assertEqual(netcheck.check("127.0.0.1", port)[0], "TCP_FAIL")

    def test_bad_target_rejected(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            netcheck.parse_target("example.com")

    def test_result_saved(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.db")
            netcheck.save(path, "h", 80, ("OK", 1.0, ""))
            con = sqlite3.connect(path)
            rows = con.execute("SELECT host, status FROM checks").fetchall()
            con.close()
        self.assertEqual(rows, [("h", "OK")])


if __name__ == "__main__":
    unittest.main()
