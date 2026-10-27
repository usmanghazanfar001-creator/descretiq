"""
Vercel serverless entrypoint. Vercel's Python runtime (@vercel/python)
auto-detects a WSGI-compatible `app` object in this file and routes
requests to it — this file only needs to import the real Flask app.

Importing app.py no longer touches the database: db.get_connection() runs db.init_db() once, lazily, just
before the first database use (see database.py). init_db() is safe to run repeatedly: every statement in it is
idempotent (CREATE TABLE IF NOT EXISTS, and column additions that check for existence first).
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402  (import after sys.path fix, intentional)
