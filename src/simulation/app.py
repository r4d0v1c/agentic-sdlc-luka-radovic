"""Simulation Service API entry point.

Stateless FastAPI application (Chapter 5.1, ADR-005): every request is
computed purely from its body, nothing is stored between requests.
"""

from fastapi import FastAPI

app = FastAPI()
