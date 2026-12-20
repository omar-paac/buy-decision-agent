"""The tests make no network calls: tracing stays off even when .env turns it on (load_dotenv never overrides a set variable)."""

import os

os.environ["LANGSMITH_TRACING"] = "false"
