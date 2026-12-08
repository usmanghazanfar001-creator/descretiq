"""
AI Discrete Math Tutor — language layer only.

This module NEVER computes a mathematical answer itself. Its only job is
to turn an already-verified deterministic result (from tutor_router.py)
into a plain-language explanation, or — when no deterministic route
exists for the question — to produce a clearly-labeled, unverified
best-effort explanation.

The Anthropic API key lives in the ANTHROPIC_API_KEY environment
variable and is read server-side only; it is never sent to the browser.
"""
import os

# The `anthropic` SDK is imported lazily, inside _client(). It takes over a second to import, and the AI tutor is a small
# fraction of traffic, so importing it at module load would add that time to every serverless cold start, i.e. to the
# first response of ordinary calculator and guide pages that never touch it.

DEFAULT_MODEL = os.environ.get("ANTHROPIC_MODEL", "").strip() or "claude-sonnet-5-5"


class TutorAIError(Exception):
    """Raised for any AI-layer failure; callers turn this into a clean
    user-facing message instead of a stack trace."""
    pass


def _client():
    try:
        import anthropic
    except ImportError:  # library not installed until `pip install -r requirements.txt`
        raise TutorAIError(
            "The AI tutor package isn't installed on the server. "
            "Run `pip install -r requirements.txt` (this adds the `anthropic` package)."
        ) from None
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise TutorAIError(
            "The AI tutor isn't configured yet. Set the ANTHROPIC_API_KEY "
            "environment variable on the server."
        )
    return anthropic.Anthropic(api_key=api_key, timeout=20.0, max_retries=1)   # bounded: never hang a request


def _complete(system, user_message, max_tokens=900):
    client = _client()
    try:
        resp = client.messages.create(
            model=DEFAULT_MODEL,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user_message}],
        )
    except Exception as e:  # anthropic.APIError and friends
        raise TutorAIError(f"The AI tutor is temporarily unavailable ({type(e).__name__}). "
                            "Please try again in a moment.")
    parts = [b.text for b in resp.content if getattr(b, "type", None) == "text"]
    return "\n".join(parts).strip()


_VERIFIED_SYSTEM_PROMPT = """You are a discrete mathematics tutor for university/college students.
You will be given a question and a mathematical result that has ALREADY been computed
and verified by a deterministic algorithm — you must treat every number and step in it
as correct and must NOT recompute, second-guess, or change any value.
Your only job is to:
1. Explain, in plain simple language, why the method/formula works and what each step means.
2. Keep it concise (150-250 words) and encouraging, aimed at a student learning the topic.
3. Do not introduce any numeric claim that isn't already present in the verified result.
Respond in plain text (no markdown headers)."""

_UNVERIFIED_SYSTEM_PROMPT = """You are a discrete mathematics tutor for university/college students.
No deterministic calculator in this application recognized the student's question, so you
are answering from reasoning alone. You MUST:
1. Begin your answer with the exact sentence: "I can't verify this with a calculator, so please
   double check this against your course material or a solved example."
2. Then give your best, clearly-explained attempt (150-250 words), showing your reasoning steps.
3. Never claim the answer is guaranteed correct.
Respond in plain text (no markdown headers)."""

_HINT_SYSTEM_PROMPT = """You are a discrete mathematics tutor. Give ONE short hint (1-3 sentences)
that nudges the student toward the right method for their question WITHOUT revealing the final
numeric answer or working through the steps. Do not solve the problem."""

_PRACTICE_SYSTEM_PROMPT = """You are a discrete mathematics tutor. Given a topic and an example
problem, write ONE new practice problem of similar difficulty and structure (not the same numbers),
on its own line, followed by a line that starts with "Answer:" giving just the final numeric/short
answer with no explanation. Keep it concise."""


def explain_verified_result(question, routed_result):
    """routed_result is a tutor_router.RoutedResult."""
    payload = (
        f"Question: {question}\n"
        f"Topic: {routed_result.topic}\n"
        f"Restated problem: {routed_result.question_restated}\n"
        f"Formula/method used: {routed_result.formula or 'N/A'}\n"
        f"Verified result (JSON): {routed_result.result}\n"
    )
    return _complete(_VERIFIED_SYSTEM_PROMPT, payload)


def explain_unverified(question):
    return _complete(_UNVERIFIED_SYSTEM_PROMPT, f"Question: {question}")


def give_hint(question):
    return _complete(_HINT_SYSTEM_PROMPT, f"Question: {question}", max_tokens=150)


def generate_practice(topic, example_question):
    payload = f"Topic: {topic}\nExample problem: {example_question}"
    return _complete(_PRACTICE_SYSTEM_PROMPT, payload, max_tokens=300)
