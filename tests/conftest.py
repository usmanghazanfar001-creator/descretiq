import os, sys
os.environ["CANONICAL_DOMAIN"] = "https://descretiq.online"
os.environ["CONTACT_EMAIL"] = "hello@descretiq.online"
os.environ["ADSENSE_PUBLISHER_ID"] = "pub-1234567890123456"
os.environ.pop("DATABASE_URL", None)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# These are standalone scripts (run with `python tests/<name>.py`), not pytest modules: importing them runs the checks
# and calls sys.exit, which aborts collection.
collect_ignore = ["test_site.py", "site_audit.py", "verify_guides.py"]
