"""Tiffin, a small lunch-ordering service. Start it with: python app.py"""
import json
import os
import signal
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import store

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8000"))
ENVIRONMENT = os.environ.get("ENVIRONMENT", "laptop")
VERSION = os.environ.get("APP_VERSION", "dev")

MENU = {"dal-rice": 90, "paneer-roti": 120, "veg-biryani": 110}  # price in rupees
MAX_BOXES = 10
PAGE = Path(__file__).with_name("static").joinpath("index.html").read_bytes()

requests_total = Counter()
counting = threading.Lock()


def problem_with(order):
    """Say what is wrong with an order, or return None if it is fine."""
    if not isinstance(order, dict) or order.get("dish") not in list(MENU):
        return "that dish is not on the menu"
    if type(order.get("boxes")) is not int or not 1 <= order["boxes"] <= MAX_BOXES:
        return f"boxes must be a whole number from 1 to {MAX_BOXES}"
    return None


class Tiffin(BaseHTTPRequestHandler):
    timeout = 20  # seconds to wait for a client that sends nothing

    def do_GET(self):
        self.answer({"/": self.page, "/api/menu": self.menu, "/healthz": self.health,
                     "/readyz": self.ready, "/metrics": self.metrics})

    def do_POST(self):
        self.answer({"/api/orders": self.order})

    def page(self):
        return 200, PAGE, "text/html; charset=utf-8"

    def menu(self):
        return 200, MENU

    def order(self):
        try:
            order = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        except ValueError:
            return 400, {"error": "send the order as JSON"}
        problem = problem_with(order)
        if problem:
            return 400, {"error": problem}
        order_id = store.save_order(order["dish"], order["boxes"])
        return 201, {"id": order_id, "total": MENU[order["dish"]] * order["boxes"]}

    def health(self):
        return 200, {"status": "ok", "version": VERSION, "environment": ENVIRONMENT}

    def ready(self):
        store.check()  # fails, and so answers 500, when the database cannot be reached
        return 200, {"status": "ready"}

    def metrics(self):
        with counting:
            lines = [f'tiffin_requests_total{{path="{path}",status="{status}"}} {n}'
                     for (path, status), n in sorted(requests_total.items())]
        text = "# TYPE tiffin_requests_total counter\n" + "".join(line + "\n" for line in lines)
        return 200, text.encode(), "text/plain; version=0.0.4"

    def answer(self, routes):
        started, error = time.perf_counter(), None
        path = self.path if self.path in routes else "other"
        try:
            status, body, *kind = routes[path]() if path in routes else (404, {"error": "not found"})
        except Exception as problem:
            status, body, kind, error = 500, {"error": "something went wrong"}, [], str(problem)
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        with counting:
            requests_total[path, status] += 1
        self.send_response(status)
        self.send_header("Content-Type", kind[0] if kind else "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        line = {"method": self.command, "path": path, "status": status,
                "ms": round((time.perf_counter() - started) * 1000, 1), "version": VERSION}
        print(json.dumps(line | ({"error": error} if error else {})), flush=True)

    def log_message(self, *args):
        pass  # answer() writes one JSON line for each request instead


class Server(ThreadingHTTPServer):
    daemon_threads = False  # so that server_close() waits for the requests in progress


if __name__ == "__main__":
    store.migrate()
    server = Server((HOST, PORT), Tiffin)
    # Asked to stop: take no new requests, finish the ones in progress, then exit.
    signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=server.shutdown).start())
    print(json.dumps({"message": f"Tiffin {VERSION} listening on {HOST}:{PORT}"}), flush=True)
    server.serve_forever()
    server.server_close()
