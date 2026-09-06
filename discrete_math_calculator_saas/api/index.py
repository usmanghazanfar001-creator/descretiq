"""
Vercel serverless entrypoint. Vercel's Python runtime (@vercel/python)
auto-detects a WSGI-compatible `app` object in this file and routes
requests to it — this file only needs to import the real Flask app.

Importing app.py runs db.init_db() at import time (see the bottom of
app.py), which is safe to run on every cold start: every statement in
it is idempotent (CREATE TABLE IF NOT EXISTS, and column additions that
check for existence first).

REQUIRES: a DATABASE_URL environment variable pointing at a real
Postgres instance (e.g. Vercel Postgres, Neon, Supabase). Without it,
database.py falls back to a local SQLite file, which does NOT persist
across Vercel invocations — every cold start would start from an empty
database, silently discarding all users and subscriptions. This is not
a warning to dismiss: set DATABASE_URL before deploying here.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app  # noqa: E402  (import after sys.path fix, intentional)
