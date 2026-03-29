"""Root conftest — set required environment variables before any test module
imports ``main`` (which instantiates ``Settings()`` at module level)."""

import os

os.environ.setdefault("SERPAPI_API_KEY", "test-key-for-testing")
