"""
Database layer for the Discrete Mathematics Calculator.

Supports two backends, chosen automatically:
  - SQLite (default) -- zero-config, used for local development and for
    any host with a persistent disk (Render, Railway, Fly.io, a VPS).
  - PostgreSQL -- used automatically when a DATABASE_URL environment
    variable is set. This is required on serverless hosts like Vercel,
    which have no persistent filesystem: a SQLite file there would be
    wiped on every cold start, losing all users/subscriptions.

Every function below (create_user, upsert_subscription, etc.) is
backend-agnostic and untouched by this split -- only get_connection() and
the schema/migration setup differ. Routes across the app call
db.get_connection() and then conn.execute(...) with '?' placeholders
directly (the sqlite3 convenience style); the _PGConnection wrapper
below reproduces that exact API on top of psycopg2 so no other file in
the project needs to change.

IMPORTANT: this Postgres path has been written carefully but has NOT
been tested against a live Postgres server (no network access in the
environment that authored it). Test it against a real instance (a free
Neon or Supabase Postgres works well) before pointing production
traffic at it.
"""
import os
import hashlib
from datetime import datetime

DATABASE_URL = os.environ.get("DATABASE_URL")
USE_POSTGRES = bool(DATABASE_URL)

if USE_POSTGRES:
    import psycopg2
    import psycopg2.extras
    IntegrityErrorClass = psycopg2.IntegrityError
else:
    import sqlite3
    IntegrityErrorClass = sqlite3.IntegrityError

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "app.db")


class _PGConnection:
    """Adapts a psycopg2 connection to the sqlite3.Connection convenience
    API (conn.execute(...), conn.executemany(...), conn.executescript(...))
    used throughout this codebase, so route files don't need per-call-site
    changes to work against Postgres. Rows come back as psycopg2 RealDictRow
    objects, which -- like sqlite3.Row -- support both row["col"] and
    dict(row)."""

    def __init__(self, dsn):
        self._conn = psycopg2.connect(dsn, cursor_factory=psycopg2.extras.RealDictCursor)

    @staticmethod
    def _to_pg(sql):
        # Every SQL string in this codebase uses '?' only as a bind
        # placeholder, never as literal query text (verified by hand) --
        # so a plain replace is safe here. Bind *values* (e.g. quiz
        # question text containing a literal '?') are passed separately
        # as params and are never touched by this.
        return sql.replace("?", "%s")

    def execute(self, sql, params=()):
        cur = self._conn.cursor()
        cur.execute(self._to_pg(sql), params)
        return cur

    def executemany(self, sql, seq_of_params):
        cur = self._conn.cursor()
        cur.executemany(self._to_pg(sql), seq_of_params)
        return cur

    def executescript(self, sql):
        # psycopg2 can run a semicolon-separated block of DDL in one
        # execute() as long as it takes no bind parameters, which is
        # true for our schema block.
        cur = self._conn.cursor()
        cur.execute(sql)
        return cur

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def get_connection():
    if USE_POSTGRES:
        return _PGConnection(DATABASE_URL)
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


SCHEMA_SQLITE = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT,
    password_hash TEXT NOT NULL,
    is_admin INTEGER DEFAULT 0,
    is_premium INTEGER DEFAULT 0,
    stripe_customer_id TEXT,
    stripe_checkout_session_id TEXT,
    upgraded_at TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS quiz_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    difficulty TEXT NOT NULL DEFAULT 'medium',
    question TEXT NOT NULL,
    option_a TEXT NOT NULL,
    option_b TEXT NOT NULL,
    option_c TEXT NOT NULL,
    option_d TEXT NOT NULL,
    correct_option TEXT NOT NULL,
    explanation TEXT
);

CREATE TABLE IF NOT EXISTS practice_problems (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    difficulty TEXT NOT NULL DEFAULT 'medium',
    problem TEXT NOT NULL,
    hint TEXT,
    solution TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    topic TEXT NOT NULL,
    score INTEGER NOT NULL,
    total INTEGER NOT NULL,
    time_taken_seconds INTEGER,
    taken_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    module TEXT NOT NULL,
    operation TEXT NOT NULL,
    input_summary TEXT NOT NULL,
    result_summary TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payment_events (
    id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    processed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS subscriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    paddle_customer_id TEXT,
    paddle_subscription_id TEXT UNIQUE,
    plan TEXT NOT NULL,
    status TEXT NOT NULL,
    price_id TEXT,
    current_period_start TEXT,
    current_period_end TEXT,
    cancel_at_period_end INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS usage_daily (
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    calculation_count INTEGER DEFAULT 0,
    ai_request_count INTEGER DEFAULT 0,
    PRIMARY KEY (user_id, day)
);
"""

# Postgres differences from the SQLite schema above:
#  - AUTOINCREMENT -> SERIAL (Postgres's auto-incrementing integer type)
#  - Column types/constraints are otherwise identical; TEXT and INTEGER
#    (used here for booleans, matching the existing 0/1 Python code) are
#    both native Postgres types.
SCHEMA_POSTGRES = """
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    email TEXT,
    password_hash TEXT NOT NULL,
    is_admin INTEGER DEFAULT 0,
    is_premium INTEGER DEFAULT 0,
    stripe_customer_id TEXT,
    stripe_checkout_session_id TEXT,
    upgraded_at TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS quiz_questions (
    id SERIAL PRIMARY KEY,
    topic TEXT NOT NULL,
    difficulty TEXT NOT NULL DEFAULT 'medium',
    question TEXT NOT NULL,
    option_a TEXT NOT NULL,
    option_b TEXT NOT NULL,
    option_c TEXT NOT NULL,
    option_d TEXT NOT NULL,
    correct_option TEXT NOT NULL,
    explanation TEXT
);

CREATE TABLE IF NOT EXISTS practice_problems (
    id SERIAL PRIMARY KEY,
    topic TEXT NOT NULL,
    difficulty TEXT NOT NULL DEFAULT 'medium',
    problem TEXT NOT NULL,
    hint TEXT,
    solution TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS scores (
    id SERIAL PRIMARY KEY,
    username TEXT NOT NULL,
    topic TEXT NOT NULL,
    score INTEGER NOT NULL,
    total INTEGER NOT NULL,
    time_taken_seconds INTEGER,
    taken_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS history (
    id SERIAL PRIMARY KEY,
    username TEXT,
    module TEXT NOT NULL,
    operation TEXT NOT NULL,
    input_summary TEXT NOT NULL,
    result_summary TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payment_events (
    id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    processed_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS subscriptions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    paddle_customer_id TEXT,
    paddle_subscription_id TEXT UNIQUE,
    plan TEXT NOT NULL,
    status TEXT NOT NULL,
    price_id TEXT,
    current_period_start TEXT,
    current_period_end TEXT,
    cancel_at_period_end INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE IF NOT EXISTS usage_daily (
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    calculation_count INTEGER DEFAULT 0,
    ai_request_count INTEGER DEFAULT 0,
    PRIMARY KEY (user_id, day)
);
"""

SCHEMA = SCHEMA_POSTGRES if USE_POSTGRES else SCHEMA_SQLITE


def migrate_db(conn):
    """
    Adds new columns to pre-existing databases created before the payment
    system existed. Neither SQLite nor (portably) Postgres has a single
    'ADD COLUMN IF NOT EXISTS' available across all versions here, so we
    check the current schema first and only add what's missing. Safe to
    run on every startup.
    """
    if USE_POSTGRES:
        rows = conn.execute(
            "SELECT column_name FROM information_schema.columns WHERE table_name = 'users'"
        ).fetchall()
        existing_cols = {row["column_name"] for row in rows}
    else:
        existing_cols = {row["name"] for row in conn.execute("PRAGMA table_info(users)").fetchall()}

    additions = {
        "email": "TEXT",
        "is_premium": "INTEGER DEFAULT 0",
        "plan": "TEXT DEFAULT 'free'",
        "stripe_customer_id": "TEXT",
        "stripe_checkout_session_id": "TEXT",
        "paddle_customer_id": "TEXT",
        "paddle_transaction_id": "TEXT",
        "payment_provider": "TEXT",
        "upgraded_at": "TEXT",
    }
    for col, coltype in additions.items():
        if col not in existing_cols:
            conn.execute(f"ALTER TABLE users ADD COLUMN {col} {coltype}")
    conn.commit()


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()
    migrate_db(conn)

    cur = conn.execute("SELECT COUNT(*) AS c FROM users")
    if cur.fetchone()["c"] == 0:
        conn.execute(
            "INSERT INTO users (username, password_hash, is_admin, created_at) VALUES (?, ?, ?, ?)",
            ("admin", hash_password("admin123"), 1, datetime.utcnow().isoformat())
        )

    cur = conn.execute("SELECT COUNT(*) AS c FROM quiz_questions")
    if cur.fetchone()["c"] == 0:
        seed_quiz_questions(conn)

    cur = conn.execute("SELECT COUNT(*) AS c FROM practice_problems")
    if cur.fetchone()["c"] == 0:
        seed_practice_problems(conn)

    conn.commit()
    conn.close()


def seed_quiz_questions(conn):
    questions = [
        ("Logic", "easy", "What is the truth value of TRUE AND FALSE?", "TRUE", "FALSE", "Undefined", "Error", "B", "AND is true only when both operands are true."),
        ("Logic", "easy", "P -> Q is false only when:", "P is true, Q is true", "P is false, Q is true", "P is true, Q is false", "P is false, Q is false", "C", "Implication is false only when the hypothesis is true and the conclusion is false."),
        ("Logic", "medium", "Which statement is a tautology?", "P AND NOT P", "P OR NOT P", "P AND Q", "P XOR P", "B", "P OR NOT P is always true (Law of Excluded Middle)."),
        ("Sets", "easy", "If A={1,2,3} and B={2,3,4}, what is A \u2229 B?", "{1,2,3,4}", "{2,3}", "{1}", "{4}", "B", "Intersection contains elements common to both sets."),
        ("Sets", "medium", "The power set of a 3-element set has how many elements?", "3", "6", "8", "9", "C", "A set with n elements has 2^n subsets: 2^3 = 8."),
        ("Sets", "easy", "What is A - B called?", "Union", "Intersection", "Set Difference", "Complement", "C", "A - B is the set difference: elements in A but not B."),
        ("Relations", "medium", "A relation that is reflexive, symmetric, and transitive is called:", "A function", "A partial order", "An equivalence relation", "A bijection", "C", "These three properties together define an equivalence relation."),
        ("Relations", "medium", "A reflexive, antisymmetric, transitive relation defines:", "An equivalence relation", "A partial order", "A total function", "A symmetric relation", "B", "Reflexive + antisymmetric + transitive = partial order."),
        ("Functions", "easy", "A function that is both injective and surjective is:", "Bijective", "Constant", "Undefined", "Partial", "A", "Injective + surjective = bijective."),
        ("Functions", "medium", "If f: A->B is injective, then:", "Every element of B has a pre-image", "No two elements of A map to the same element of B", "f has no inverse", "A and B must be equal size", "B", "Injective means distinct inputs map to distinct outputs."),
        ("Counting", "easy", "5! equals:", "20", "60", "120", "24", "C", "5! = 5x4x3x2x1 = 120."),
        ("Counting", "medium", "How many ways to choose 2 items from 5 (order doesn't matter)?", "10", "20", "5", "25", "A", "C(5,2) = 10."),
        ("Counting", "medium", "How many ways to arrange 3 items from 5 (order matters)?", "10", "60", "15", "20", "B", "P(5,3) = 5x4x3 = 60."),
        ("Number Theory", "easy", "Is 17 a prime number?", "Yes", "No", "Only if even", "Cannot determine", "A", "17 has no divisors other than 1 and itself."),
        ("Number Theory", "medium", "gcd(12, 18) equals:", "2", "3", "6", "36", "C", "The greatest common divisor of 12 and 18 is 6."),
        ("Number Theory", "hard", "The modular inverse of 3 mod 7 is:", "2", "3", "5", "6", "C", "3 x 5 = 15 = 2x7+1, so 15 mod 7 = 1."),
        ("Proofs", "medium", "Proof by contrapositive of 'P -> Q' proves instead:", "Q -> P", "NOT Q -> NOT P", "NOT P -> NOT Q", "P -> NOT Q", "B", "Contrapositive of P->Q is (NOT Q) -> (NOT P)."),
        ("Proofs", "hard", "Mathematical induction requires which two parts?", "Hypothesis and conclusion", "Base case and inductive step", "Direct and indirect proof", "Union and intersection", "B", "Induction needs a base case and an inductive step."),
    ]
    conn.executemany(
        "INSERT INTO quiz_questions (topic, difficulty, question, option_a, option_b, option_c, option_d, correct_option, explanation) VALUES (?,?,?,?,?,?,?,?,?)",
        questions
    )


def seed_practice_problems(conn):
    problems = [
        ("Logic", "easy", "Construct a truth table for P AND (NOT Q).",
         "Consider all combinations of P and Q (TT, TF, FT, FF).",
         "P AND (NOT Q) is true only when P is TRUE and Q is FALSE. Table: (T,T)=F, (T,F)=T, (F,T)=F, (F,F)=F."),
        ("Sets", "easy", "Given A={1,2,3,4} and B={3,4,5,6}, find A \u222a B and A \u2229 B.",
         "Union combines all elements; intersection keeps only common elements.",
         "A \u222a B = {1,2,3,4,5,6}; A \u2229 B = {3,4}"),
        ("Relations", "medium", "Determine if R = {(1,1),(2,2),(3,3),(1,2),(2,1)} on {1,2,3} is an equivalence relation.",
         "Check reflexive, symmetric, and transitive properties.",
         "R is reflexive (all (x,x) present), symmetric ((1,2) and (2,1) both present), and transitive. Yes, it is an equivalence relation with classes {1,2} and {3}."),
        ("Functions", "medium", "Is f(x) = x\u00b2 from Z to Z injective? Surjective?",
         "Try x=2 and x=-2. Can every integer be a perfect square?",
         "Not injective (f(2)=f(-2)=4). Not surjective (e.g. 3 has no integer square root). So f is neither."),
        ("Counting", "medium", "In how many ways can 4 people be seated in a row?",
         "This is a permutation of all 4 people.",
         "4! = 24 ways."),
        ("Number Theory", "hard", "Find gcd(252, 105) using the Euclidean algorithm.",
         "Repeatedly apply a = bq + r.",
         "252 = 2(105)+42; 105 = 2(42)+21; 42 = 2(21)+0. gcd = 21."),
        ("Proofs", "hard", "Prove that the sum of two odd integers is even.",
         "Let the two odd integers be 2k+1 and 2j+1.",
         "(2k+1)+(2j+1) = 2k+2j+2 = 2(k+j+1), which is divisible by 2, hence even."),
    ]
    conn.executemany(
        "INSERT INTO practice_problems (topic, difficulty, problem, hint, solution) VALUES (?,?,?,?,?)",
        problems
    )


# ---------------------------------------------------------------------------
# User accounts & premium status
# ---------------------------------------------------------------------------

def create_user(username, password, email=None):
    """Creates a regular (non-admin, non-premium) user. Returns the new user's
    id, or None if the username is already taken."""
    conn = get_connection()
    try:
        if USE_POSTGRES:
            # psycopg2 has no cursor.lastrowid (unlike sqlite3), so we ask
            # Postgres to hand the new id back directly via RETURNING.
            cur = conn.execute(
                "INSERT INTO users (username, email, password_hash, is_admin, is_premium, created_at) "
                "VALUES (?, ?, ?, 0, 0, ?) RETURNING id",
                (username, email, hash_password(password), datetime.utcnow().isoformat())
            )
            new_id = cur.fetchone()["id"]
        else:
            cur = conn.execute(
                "INSERT INTO users (username, email, password_hash, is_admin, is_premium, created_at) "
                "VALUES (?, ?, ?, 0, 0, ?)",
                (username, email, hash_password(password), datetime.utcnow().isoformat())
            )
            new_id = cur.lastrowid
        conn.commit()
        return new_id
    except IntegrityErrorClass:
        conn.rollback()
        return None
    finally:
        conn.close()


def get_user_by_username(username):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_id(user_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def verify_login(username, password):
    user = get_user_by_username(username)
    if user and user["password_hash"] == hash_password(password):
        return user
    return None


def set_user_premium(user_id, stripe_customer_id=None, stripe_checkout_session_id=None,
                      paddle_customer_id=None, paddle_transaction_id=None, provider=None):
    """Marks a user as premium (lifetime access). Called from a payment
    provider's webhook, and as a fallback from the success-redirect/confirm
    step. Works for either Stripe or Paddle -- pass whichever ids apply.
    This is the legacy one-time-payment path; new signups should go through
    the subscription plan system below (upsert_subscription)."""
    conn = get_connection()
    conn.execute(
        "UPDATE users SET is_premium=1, "
        "stripe_customer_id=COALESCE(?, stripe_customer_id), "
        "stripe_checkout_session_id=COALESCE(?, stripe_checkout_session_id), "
        "paddle_customer_id=COALESCE(?, paddle_customer_id), "
        "paddle_transaction_id=COALESCE(?, paddle_transaction_id), "
        "payment_provider=COALESCE(?, payment_provider), "
        "upgraded_at=? "
        "WHERE id=?",
        (stripe_customer_id, stripe_checkout_session_id, paddle_customer_id, paddle_transaction_id,
         provider, datetime.utcnow().isoformat(), user_id)
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Subscription plans (Free / Student / Annual / Pro AI)
# ---------------------------------------------------------------------------
# "annual" is billing-cycle, not a separate feature tier -- it grants the same
# access as "student". Rank is used for tier comparisons (e.g. "does this
# user have at least student-level access").
PLAN_RANK = {"free": 0, "student": 1, "annual": 1, "pro_ai": 2}


def get_effective_plan(user):
    """Returns the plan that should govern access right now. Falls back to
    the legacy one-time-payment flag for users who paid before the
    subscription system existed, so they don't lose access."""
    plan = (user.get("plan") or "free")
    if plan == "free" and user.get("is_premium"):
        return "student"
    return plan


def user_has_plan(user, required_plan):
    """True if the user's effective plan is at or above required_plan's tier."""
    effective = get_effective_plan(user)
    return PLAN_RANK.get(effective, 0) >= PLAN_RANK.get(required_plan, 0)


def upsert_subscription(user_id, paddle_subscription_id, plan, status, price_id=None,
                         paddle_customer_id=None, current_period_start=None,
                         current_period_end=None, cancel_at_period_end=False):
    """Creates or updates the subscription row for a Paddle subscription id,
    and syncs users.plan so access checks stay cheap (no join needed on
    every request). Called from the Paddle webhook on subscription.created/
    updated/canceled."""
    now = datetime.utcnow().isoformat()
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM subscriptions WHERE paddle_subscription_id=?", (paddle_subscription_id,)
    ).fetchone()
    if existing:
        conn.execute(
            "UPDATE subscriptions SET plan=?, status=?, price_id=COALESCE(?, price_id), "
            "current_period_start=COALESCE(?, current_period_start), "
            "current_period_end=COALESCE(?, current_period_end), "
            "cancel_at_period_end=?, updated_at=? WHERE paddle_subscription_id=?",
            (plan, status, price_id, current_period_start, current_period_end,
             int(cancel_at_period_end), now, paddle_subscription_id)
        )
    else:
        conn.execute(
            "INSERT INTO subscriptions (user_id, paddle_customer_id, paddle_subscription_id, plan, "
            "status, price_id, current_period_start, current_period_end, cancel_at_period_end, "
            "created_at, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (user_id, paddle_customer_id, paddle_subscription_id, plan, status, price_id,
             current_period_start, current_period_end, int(cancel_at_period_end), now, now)
        )

    # Sync the denormalized plan onto the user row. An active/trialing
    # subscription grants the plan; anything else (canceled, past_due,
    # paused) drops the user back to free -- we never trust "canceled but
    # keep access" without an explicit currentPeriodEnd check, since Paddle
    # sends a final period-end date and the frontend should show that
    # separately rather than us silently extending access.
    effective_plan = plan if status in ("active", "trialing") else "free"
    conn.execute(
        "UPDATE users SET plan=?, paddle_customer_id=COALESCE(?, paddle_customer_id), "
        "payment_provider='paddle', upgraded_at=? WHERE id=?",
        (effective_plan, paddle_customer_id, now, user_id)
    )
    conn.commit()
    conn.close()


def get_subscription_by_paddle_id(paddle_subscription_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM subscriptions WHERE paddle_subscription_id=?", (paddle_subscription_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_active_subscription_for_user(user_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM subscriptions WHERE user_id=? AND status IN ('active','trialing') "
        "ORDER BY updated_at DESC LIMIT 1", (user_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------------------------------------------------------------------------
# Daily usage tracking (for Free-tier calculation limits and Pro-AI request
# limits). Server-side only -- never trust a client-reported count.
# ---------------------------------------------------------------------------

def _today():
    return datetime.utcnow().strftime("%Y-%m-%d")


def get_usage_today(user_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM usage_daily WHERE user_id=? AND day=?", (user_id, _today())
    ).fetchone()
    conn.close()
    if row:
        return dict(row)
    return {"user_id": user_id, "day": _today(), "calculation_count": 0, "ai_request_count": 0}


def increment_usage(user_id, calculations=0, ai_requests=0):
    conn = get_connection()
    conn.execute(
        "INSERT INTO usage_daily (user_id, day, calculation_count, ai_request_count) "
        "VALUES (?, ?, ?, ?) "
        "ON CONFLICT(user_id, day) DO UPDATE SET "
        "calculation_count = usage_daily.calculation_count + excluded.calculation_count, "
        "ai_request_count = usage_daily.ai_request_count + excluded.ai_request_count",
        (user_id, _today(), calculations, ai_requests)
    )
    conn.commit()
    conn.close()


def get_user_by_stripe_customer_id(stripe_customer_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE stripe_customer_id=?", (stripe_customer_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------------------------------------------------------------------------
# Payment webhook idempotency (Stripe and Paddle)
# ---------------------------------------------------------------------------

def payment_event_already_processed(event_id):
    conn = get_connection()
    row = conn.execute("SELECT id FROM payment_events WHERE id=?", (event_id,)).fetchone()
    conn.close()
    return row is not None


def mark_payment_event_processed(event_id, event_type):
    conn = get_connection()
    if USE_POSTGRES:
        conn.execute(
            "INSERT INTO payment_events (id, event_type, processed_at) VALUES (?, ?, ?) "
            "ON CONFLICT (id) DO NOTHING",
            (event_id, event_type, datetime.utcnow().isoformat())
        )
    else:
        conn.execute(
            "INSERT OR IGNORE INTO payment_events (id, event_type, processed_at) VALUES (?, ?, ?)",
            (event_id, event_type, datetime.utcnow().isoformat())
        )
    conn.commit()
    conn.close()


def log_history(username, module, operation, input_summary, result_summary):
    conn = get_connection()
    conn.execute(
        "INSERT INTO history (username, module, operation, input_summary, result_summary, created_at) VALUES (?,?,?,?,?,?)",
        (username, module, operation, input_summary[:300], result_summary[:300], datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()


def get_history(username=None, limit=100):
    conn = get_connection()
    if username:
        rows = conn.execute(
            "SELECT * FROM history WHERE username=? ORDER BY id DESC LIMIT ?", (username, limit)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM history ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]
