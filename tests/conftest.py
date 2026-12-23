import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Load simple_agent/.env for local runs; CI passes the key as an env var.
try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / "simple_agent" / ".env")
except ImportError:
    pass

os.environ.setdefault("GOOGLE_GENAI_USE_ENTERPRISE", "FALSE")
