"""Lightweight HTTP API exposing GET /jobs on top of jobfeed.feed."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

JOBS_DATA = load("data/jobs.json")


class JobFeedHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path != "/jobs":
            self._send_json(404, {"error": "Not found. Use GET /jobs"})
            return

        params = parse_qs(parsed.query)
        city = params.get("city", [None])[0]
        q = params.get("q", [None])[0]
        fresher_param = params.get("fresher_only", ["true"])[0].lower()
        fresher_only = fresher_param not in ("false", "0", "no")

        results = search(
            JOBS_DATA,
            city=city,
            role_contains=q,
            fresher_only=fresher_only,
        )
        self._send_json(200, {"count": len(results), "jobs": results})

    def _send_json(self, status_code, payload):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run(host="127.0.0.1", port=8000):
    server = HTTPServer((host, port), JobFeedHandler)
    print(f"Serving job search API at http://{host}:{port}/jobs")
    server.serve_forever()


if __name__ == "__main__":
    run()