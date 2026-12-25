"""Run with: python -m unittest -v"""
import json
import os
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

os.environ.setdefault("SQLITE_FILE", os.path.join(tempfile.mkdtemp(), "test.db"))
import app
import store


class Rules(unittest.TestCase):
    """Unit tests: one function, no server, no database."""

    def test_a_normal_order_is_fine(self):
        self.assertIsNone(app.problem_with({"dish": "dal-rice", "boxes": 2}))

    def test_an_unknown_dish_is_refused(self):
        self.assertIn("menu", app.problem_with({"dish": "pizza", "boxes": 1}))

    def test_too_many_boxes_are_refused(self):
        self.assertIn("boxes", app.problem_with({"dish": "dal-rice", "boxes": app.MAX_BOXES + 1}))


class Service(unittest.TestCase):
    """Integration tests: the real server and a real database, over HTTP."""

    @classmethod
    def setUpClass(cls):
        store.migrate()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Tiffin)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_an_order_is_saved_and_priced(self):
        order = json.dumps({"dish": "dal-rice", "boxes": 2}).encode()
        with urlopen(self.url + "/api/orders", data=order) as reply:
            self.assertEqual(reply.status, 201)
            self.assertEqual(json.load(reply)["total"], 180)

    def test_a_bad_order_gets_400(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.url + "/api/orders", data=b'{"dish": "pizza", "boxes": 1}')
        self.assertEqual(caught.exception.code, 400)
        caught.exception.close()

    def test_the_service_is_ready(self):
        with urlopen(self.url + "/readyz") as reply:
            self.assertEqual(reply.status, 200)


if __name__ == "__main__":
    unittest.main()
