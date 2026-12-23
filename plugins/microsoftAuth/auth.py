from pathlib import Path

from msal import PublicClientApplication, SerializableTokenCache

CLIENT_ID = "ff3c7cff-c8fc-47c9-968e-96121f63e6c0"  # move to config/env later
AUTHORITY = "https://login.microsoftonline.com/consumers"
CACHE_FILE = Path.home() / ".msalcache.bin"

# Created on first use, not at import time
_app = None
cache = None


def get_app():
    """Build the MSAL app on first call. This is the step that uses the network."""
    global _app, cache
    if _app is None:
        cache = SerializableTokenCache()
        if CACHE_FILE.exists():
            cache.deserialize(CACHE_FILE.read_text())
        _app = PublicClientApplication(
            CLIENT_ID,
            authority=AUTHORITY,
            token_cache=cache,
            timeout=10,  # fail with an error after 10s instead of hanging
        )
    return _app


def save_cache():
    if cache is not None and cache.has_state_changed:
        CACHE_FILE.write_text(cache.serialize())


def get_token(scopes):
    # get token from cache before trying login
    app = get_app()

    result = None
    accounts = app.get_accounts()
    if accounts:
        result = app.acquire_token_silent(scopes, account=accounts[0])

    if not result or "access_token" not in result:
        # nothing usable in the cache, or silent failed: sign in via the browser
        result = app.acquire_token_interactive(scopes=scopes)

    if "access_token" in result:
        save_cache()
        return result["access_token"]
    raise Exception(f"Could not obtain access token: {result.get('error_description')}")