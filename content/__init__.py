"""
Original educational content for each calculator page.

Each entry in GUIDES is keyed by the module slug (same slug as the URL) and is
rendered by templates/_study_guide.html. Keeping the prose in data (rather than
copy-pasted into 20 templates) makes it easy to review, correct, and extend.

Every numeric worked example here is checked by tests/verify_guides.py.

Schema per guide:
    intro:        [paragraph, ...]
    concepts:     [(title, body), ...]
    examples:     [{"title", "problem", "steps": [...], "answer"}, ...]
    mistakes:     [str, ...]
    applications: [str, ...]
    practice:     [(question, answer), ...]
Inline markup allowed in strings: `code` and **bold** (see inline_md filter).
"""
from .logic_sets import GUIDES as _a
from .counting_nt import GUIDES as _b
from .graphs import GUIDES as _c
from .systems import GUIDES as _d

GUIDES = {**_a, **_b, **_c, **_d}
