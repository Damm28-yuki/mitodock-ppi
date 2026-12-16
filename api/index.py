"""
Vercel Python Serverless Function entrypoint for MitoDock-PPI.
Routes all /api/* requests through the existing MitoDockHandler (BaseHTTPRequestHandler).
"""

import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(ROOT_DIR, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from server import MitoDockHandler  # noqa: E402


class handler(MitoDockHandler):
    """Vercel Python runtime invokes this BaseHTTPRequestHandler subclass."""
    pass
