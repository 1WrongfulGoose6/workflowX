import os
from msal import PublicClientApplication, SerializableTokenCache

def _save_cache(cache):
    if cache.has_state_changed:
        open(cache_filename, "w").write(cache.serialize())

def get_token(scopes):
    """Get a token from cache or login if needed."""
    result = None
    accounts = app.get_accounts()
    if accounts:
        # If there are accounts in cache, let's try to get a token silently first
        chosen = accounts[0]  # just pick the first account for simplicity
        result = app.acquire_token_silent(scopes, account=chosen)

    if not result or "access_token" not in result:
        # No suitable token exists in cache. Let's get a new one from AAD.
        result = app.acquire_token_interactive(scopes=scopes)

    if "access_token" in result:
        _save_cache(cache)
        return result["access_token"]
    else:
        raise Exception(f"Could not obtain access token: {result.get('error_description')}")
    
# checking cache for tokens to skip login and reduce api calls
cache_filename = os.path.join(os.getenv("HOME"), ".msal_cache.bin")

cache = SerializableTokenCache()
if os.path.exists(cache_filename):
    cache.deserialize(open(cache_filename, "r").read())

app = PublicClientApplication(
    client_id="ff3c7cff-c8fc-47c9-968e-96121f63e6c0",
    authority="https://login.microsoftonline.com/consumers",
    token_cache=cache
)

