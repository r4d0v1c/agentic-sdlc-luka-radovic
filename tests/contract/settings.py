"""Addresses of the running kata used by the end-to-end tests."""

import os

GATEWAY_URL = os.environ.get("GATEWAY_URL", "http://localhost:8080")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:8080")
