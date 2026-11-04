"""
Database layer for the Discrete Mathematics Calculator.

Supports two backends, chosen automatically:
  - SQLite (default) -- zero-config, used for local development and for
    any host with a persistent disk (Render, Railway, Fly.io, a VPS).
  - PostgreSQL -- used automatically when a DATABASE_URL environment
    variable is set. This is required on serverless hosts like Vercel,
    which have no persistent filesystem: a SQLite file there would be
    wiped on every cold start, losing all users and history.

Every function below (create_user, log_history, etc.) is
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
import re
import hashlib
import threading
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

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


def _connect():
    """Open a raw connection. Use get_connection() everywhere except inside init_db()."""
    if USE_POSTGRES:
        return _PGConnection(DATABASE_URL)
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# --- Lazy initialisation ---------------------------------------------------------------------------------
# init_db() (schema, migrations, admin provisioning from env vars, seeding) used to run while the app module
# was being imported, i.e. on EVERY serverless cold start, even for pages that never touch the database (guides,
# tool pages, the glossary...). It now runs exactly once per process, immediately before the first database use,
# with unchanged logic. Anything that needs the database still sees a fully initialised one.
_init_lock = threading.RLock()
_init_state = {"done": False, "running": False}


def ensure_initialised():
    if _init_state["done"]:
        return
    with _init_lock:                      # other threads wait here until initialisation has finished
        if _init_state["done"] or _init_state["running"]:   # 'running' = re-entrant call from init_db itself
            return
        _init_state["running"] = True
        try:
            init_db()
            _init_state["done"] = True
        finally:
            _init_state["running"] = False


def get_connection():
    ensure_initialised()
    return _connect()


SCHEMA_SQLITE = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT,
    password_hash TEXT NOT NULL,
    is_admin INTEGER DEFAULT 0,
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

CREATE TABLE IF NOT EXISTS usage_daily (
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    calculation_count INTEGER DEFAULT 0,
    PRIMARY KEY (user_id, day)
);

CREATE TABLE IF NOT EXISTS ai_usage_daily (
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    request_count INTEGER DEFAULT 0,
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

CREATE TABLE IF NOT EXISTS usage_daily (
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    calculation_count INTEGER DEFAULT 0,
    PRIMARY KEY (user_id, day)
);

CREATE TABLE IF NOT EXISTS ai_usage_daily (
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    request_count INTEGER DEFAULT 0,
    PRIMARY KEY (user_id, day)
);
"""

SCHEMA = SCHEMA_POSTGRES if USE_POSTGRES else SCHEMA_SQLITE


def migrate_db(conn):
    """
    Adds new columns to pre-existing databases created before this
    version of the schema. Neither SQLite nor (portably) Postgres has a
    single 'ADD COLUMN IF NOT EXISTS' available across all versions
    here, so we check the current schema first and only add what's
    missing. Safe to run on every startup.

    Deliberately does NOT touch the old payment-era columns
    (is_premium, plan, stripe_*, paddle_*, upgraded_at) or the old
    payment_events/subscriptions tables that may still exist on a
    database created by an earlier version of this app -- SQLite can't
    drop columns without rebuilding the table, and there's no reader
    left anywhere in the app for that data, so it's simply inert if
    still present. A fresh database created by SCHEMA above never gets
    them in the first place.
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
        # Brute-force lockout bookkeeping -- see register_failed_login()
        # and is_account_locked() below.
        "failed_login_attempts": "INTEGER DEFAULT 0",
        "locked_until": "TEXT",
    }
    for col, coltype in additions.items():
        if col not in existing_cols:
            conn.execute(f"ALTER TABLE users ADD COLUMN {col} {coltype}")
    conn.commit()


def hash_password(password):
    """Salted, deliberately-slow hash (scrypt, via Werkzeug) -- replaces the
    old hashlib.sha256(password) scheme, which had no per-user salt and was
    fast enough to brute-force at billions of guesses/second on commodity
    hardware, making precomputed rainbow-table attacks trivial against it.
    See verify_password() for how existing accounts hashed under the old
    scheme keep working and get upgraded automatically."""
    return generate_password_hash(password)


_LEGACY_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def _is_legacy_hash(stored_hash):
    """The old scheme produced a bare 64-char lowercase hex SHA-256 digest.
    Every hash Werkzeug produces is prefixed with a named method, e.g.
    'scrypt:...' or 'pbkdf2:sha256:...', so this pattern can never match a
    hash created by the new scheme -- there's no ambiguity between formats."""
    return bool(stored_hash) and bool(_LEGACY_SHA256_RE.match(stored_hash))


def verify_password(stored_hash, password):
    """Checks a password against a stored hash, transparently supporting
    both the old and new hash formats. Legacy hashes are verified with the
    old (weak) scheme purely so existing accounts don't get locked out;
    authenticate() below re-hashes the password with hash_password() the
    moment a legacy-hash login succeeds, so each account is migrated to the
    stronger scheme automatically on its next successful login."""
    if not stored_hash:
        return False
    if _is_legacy_hash(stored_hash):
        return hashlib.sha256(password.encode("utf-8")).hexdigest() == stored_hash
    return check_password_hash(stored_hash, password)


def set_password_hash(user_id, password):
    conn = get_connection()
    conn.execute(
        "UPDATE users SET password_hash=? WHERE id=?",
        (hash_password(password), user_id),
    )
    conn.commit()
    conn.close()


# ===== Login rate limiting / brute-force lockout =====
#
# After MAX_FAILED_LOGIN_ATTEMPTS wrong passwords in a row, an account is
# locked for LOGIN_LOCKOUT_MINUTES. Deliberately keyed by username (stored
# in the users table itself) rather than by IP or an in-memory counter:
# this app can run on Vercel's serverless functions, which have no shared
# memory between invocations and no persistent disk, so anything not
# written to the database would silently reset on every cold start.
MAX_FAILED_LOGIN_ATTEMPTS = 5
LOGIN_LOCKOUT_MINUTES = 15


def is_account_locked(user):
    """Returns (locked: bool, seconds_remaining: int) for an already-fetched
    user row."""
    locked_until = user["locked_until"] if user else None
    if not locked_until:
        return False, 0
    remaining = (datetime.fromisoformat(locked_until) - datetime.utcnow()).total_seconds()
    if remaining > 0:
        return True, int(remaining)
    return False, 0


def register_failed_login(username):
    """Increments the failed-attempt counter for an existing account and
    locks it once MAX_FAILED_LOGIN_ATTEMPTS is reached. A no-op for
    usernames that don't exist -- there's no account to protect, and
    pretending to lock a nonexistent account would let an attacker use the
    lockout message itself to enumerate which usernames are registered."""
    conn = get_connection()
    row = conn.execute(
        "SELECT id, failed_login_attempts FROM users WHERE username=?", (username,)
    ).fetchone()
    if not row:
        conn.close()
        return
    attempts = (row["failed_login_attempts"] or 0) + 1
    if attempts >= MAX_FAILED_LOGIN_ATTEMPTS:
        locked_until = (datetime.utcnow() + timedelta(minutes=LOGIN_LOCKOUT_MINUTES)).isoformat()
        conn.execute(
            "UPDATE users SET failed_login_attempts=?, locked_until=? WHERE id=?",
            (attempts, locked_until, row["id"]),
        )
    else:
        conn.execute(
            "UPDATE users SET failed_login_attempts=? WHERE id=?", (attempts, row["id"])
        )
    conn.commit()
    conn.close()


def clear_failed_logins(user_id):
    conn = get_connection()
    conn.execute(
        "UPDATE users SET failed_login_attempts=0, locked_until=NULL WHERE id=?", (user_id,)
    )
    conn.commit()
    conn.close()


def authenticate(username, password):
    """Full login check: verifies credentials, enforces the lockout above,
    and lazily upgrades legacy password hashes. Returns a dict:
        {"user": <row or None>, "locked": bool, "retry_after": int}
    "locked" True means the account exists but is temporarily locked out
    (retry_after is seconds remaining) -- password isn't even checked in
    that case. Otherwise "user" is the row on success, or None for any
    invalid username/password combination.
    """
    user = get_user_by_username(username)
    if user:
        locked, remaining = is_account_locked(user)
        if locked:
            return {"user": None, "locked": True, "retry_after": remaining}

    if not user or not verify_password(user["password_hash"], password):
        register_failed_login(username)
        return {"user": None, "locked": False, "retry_after": 0}

    if _is_legacy_hash(user["password_hash"]):
        set_password_hash(user["id"], password)
    clear_failed_logins(user["id"])
    return {"user": user, "locked": False, "retry_after": 0}


def _provision_admin_account(conn):
    """Creates or updates the ONE admin account this app trusts.

    No default/guessable admin credentials are ever seeded. Two ways to
    control who that account is:

    1. Set ADMIN_USERNAME + ADMIN_PASSWORD in the environment (.env). On
       every startup this upserts exactly that account as the admin and
       resets its password to match the env value -- so you always know
       the current admin login, and nobody else can log in as admin
       unless they also have your server's environment variables.
    2. Leave them unset (e.g. first-ever local run): a random, strong
       password is generated with `secrets`, the account is created as
       username "admin", and the password is printed ONCE to the server
       console/log -- never written to the database in plaintext, never
       shown in any web page or error message. Change it immediately
       from /account after your first login, or set ADMIN_PASSWORD and
       restart to take back control deterministically.

    PROMOTE_TO_ADMIN=<username> remains supported as a way to also grant
    admin to an already-registered account (e.g. your normal login),
    independent of the single seeded admin above.
    """
    import secrets

    admin_username = os.environ.get("ADMIN_USERNAME", "").strip()
    admin_password = os.environ.get("ADMIN_PASSWORD", "")

    if admin_username and admin_password:
        existing = conn.execute(
            "SELECT id FROM users WHERE username=?", (admin_username,)
        ).fetchone()
        if existing:
            conn.execute(
                "UPDATE users SET password_hash=?, is_admin=1 WHERE id=?",
                (hash_password(admin_password), existing["id"]),
            )
        else:
            conn.execute(
                "INSERT INTO users (username, password_hash, is_admin, created_at) "
                "VALUES (?, ?, 1, ?)",
                (admin_username, hash_password(admin_password), datetime.utcnow().isoformat()),
            )
        return

    cur = conn.execute("SELECT COUNT(*) AS c FROM users WHERE is_admin=1")
    if cur.fetchone()["c"] == 0:
        generated_password = secrets.token_urlsafe(12)
        conn.execute(
            "INSERT INTO users (username, password_hash, is_admin, created_at) VALUES (?, ?, 1, ?)",
            ("admin", hash_password(generated_password), datetime.utcnow().isoformat())
        )
        print("=" * 70)
        print(" ADMIN ACCOUNT CREATED -- SAVE THIS, IT IS SHOWN ONLY ONCE")
        print(f"   username: admin")
        print(f"   password: {generated_password}")
        print(" Set ADMIN_USERNAME / ADMIN_PASSWORD in your environment to")
        print(" control this deterministically instead. Change this password")
        print(" from /account after logging in.")
        print("=" * 70)


def init_db():
    """Create/upgrade the schema and apply env-driven setup. Called once, lazily, by ensure_initialised()."""
    conn = _connect()
    conn.executescript(SCHEMA)
    conn.commit()
    migrate_db(conn)

    _provision_admin_account(conn)

    cur = conn.execute("SELECT COUNT(*) AS c FROM quiz_questions")
    if cur.fetchone()["c"] == 0:
        seed_quiz_questions(conn)

    cur = conn.execute("SELECT COUNT(*) AS c FROM practice_problems")
    if cur.fetchone()["c"] == 0:
        seed_practice_problems(conn)

    # Promote a real account to admin via an env var. Set
    # PROMOTE_TO_ADMIN=<username> in the environment and redeploy -- this
    # runs on every startup, so it's safe to leave set permanently: it's a
    # no-op once the account is already an admin, and does nothing at all
    # if the named username doesn't exist yet (e.g. redeploying before
    # that person has registered).
    promote_username = os.environ.get("PROMOTE_TO_ADMIN", "").strip()
    if promote_username:
        conn.execute(
            "UPDATE users SET is_admin=1 WHERE username=? AND is_admin=0",
            (promote_username,),
        )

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
# User accounts
# ---------------------------------------------------------------------------

def create_user(username, password, email=None):
    """Creates a regular (non-admin) user. Returns the new user's
    id, or None if the username is already taken."""
    conn = get_connection()
    try:
        if USE_POSTGRES:
            # psycopg2 has no cursor.lastrowid (unlike sqlite3), so we ask
            # Postgres to hand the new id back directly via RETURNING.
            cur = conn.execute(
                "INSERT INTO users (username, email, password_hash, is_admin, created_at) "
                "VALUES (?, ?, ?, 0, ?) RETURNING id",
                (username, email, hash_password(password), datetime.utcnow().isoformat())
            )
            new_id = cur.fetchone()["id"]
        else:
            cur = conn.execute(
                "INSERT INTO users (username, email, password_hash, is_admin, created_at) "
                "VALUES (?, ?, ?, 0, ?)",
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
    """Backward-compatible wrapper around authenticate() that returns just
    the user row (or None), for any caller that doesn't need lockout
    details. Prefer authenticate() directly in new code so a locked-out
    account can be reported to the user distinctly from a wrong password."""
    return authenticate(username, password)["user"]


# ---------------------------------------------------------------------------
# Daily usage tracking. Purely informational now (there are no paid plans
# or calculation limits) -- kept so calculation counts can still be shown
# or reported on later if useful.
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
    return {"user_id": user_id, "day": _today(), "calculation_count": 0}


def increment_usage(user_id, calculations=0):
    conn = get_connection()
    conn.execute(
        "INSERT INTO usage_daily (user_id, day, calculation_count) "
        "VALUES (?, ?, ?) "
        "ON CONFLICT(user_id, day) DO UPDATE SET "
        "calculation_count = usage_daily.calculation_count + excluded.calculation_count",
        (user_id, _today(), calculations)
    )
    conn.commit()
    conn.close()


def consume_ai_request(user_id, daily_limit):
    """Count one AI-tutor request for this user today. Returns (allowed, used_so_far).

    The counter is incremented first and then compared, so two simultaneous requests cannot both slip under the limit.
    Rejected attempts still count, which also stops a script from hammering the endpoint at the limit."""
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO ai_usage_daily (user_id, day, request_count) VALUES (?, ?, 1) "
            "ON CONFLICT(user_id, day) DO UPDATE SET request_count = ai_usage_daily.request_count + 1",
            (user_id, _today()))
        conn.commit()
        row = conn.execute("SELECT request_count FROM ai_usage_daily WHERE user_id=? AND day=?",
                           (user_id, _today())).fetchone()
        used = row["request_count"]
    finally:
        conn.close()
    return used <= daily_limit, used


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
