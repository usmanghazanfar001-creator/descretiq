"""
Database layer for the Discrete Mathematics Calculator.
Uses SQLite via Python's built-in sqlite3 module. No ORM, to keep the
project dependency-light and easy to inspect for a course demonstration.
"""
import sqlite3
import os
import hashlib
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "app.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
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
"""


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    conn = get_connection()
    conn.executescript(SCHEMA)
    conn.commit()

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
