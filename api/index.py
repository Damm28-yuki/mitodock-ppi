"""
Vercel Python Serverless Function entrypoint for MitoDock-PPI.
Restores the original request path from Vercel's rewrite parameter (__vpath)
and delegates all routes (/api/* and frontend/*) to MitoDockHandler.
"""

import os
import sys
import urllib.parse

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from server import MitoDockHandler  # noqa: E402


class handler(MitoDockHandler):
    """Vercel Python runtime invokes this BaseHTTPRequestHandler subclass."""

    def _restore_vercel_path(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
        if "__vpath" in qs:
            real_path = qs.pop("__vpath")[0] or "/"
            if not real_path.startswith("/"):
                real_path = "/" + real_path
            rem_query = urllib.parse.urlencode(qs, doseq=True)
            self.path = f"{real_path}?{rem_query}" if rem_query else real_path

    def do_OPTIONS(self):
        self._restore_vercel_path()
        return super().do_OPTIONS()

    def do_GET(self):
        self._restore_vercel_path()
        return super().do_GET()

    def do_POST(self):
        self._restore_vercel_path()
        return super().do_POST()
