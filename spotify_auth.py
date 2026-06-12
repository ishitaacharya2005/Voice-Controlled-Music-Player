#!/usr/bin/env python3
"""
spotify_auth.py

Standalone script that performs Spotify OAuth and returns an authenticated
spotipy.Spotify client. It first tries automatic auth (Spotipy opens a browser
and captures the redirect). If that doesn't work (e.g. no local callback),
it falls back to a manual flow where you paste the redirected URL.

Usage:
  # Option A: set environment variables beforehand (recommended)
  setx SPOTIPY_CLIENT_ID "your-client-id"
  setx SPOTIPY_CLIENT_SECRET "your-client-secret"
  setx SPOTIPY_REDIRECT_URI "http://localhost:8888/callback"
  (Restart terminal for setx to take effect)
  python spotify_auth.py

  # Option B: run and type/paste credentials when prompted
  python spotify_auth.py
"""

import os
import sys
import webbrowser
import traceback

try:
    import spotipy
    from spotipy import Spotify
    from spotipy.oauth2 import SpotifyOAuth
except Exception as e:
    print("spotipy is required. Install with: pip install spotipy")
    raise

SCOPE = "user-modify-playback-state user-read-playback-state user-read-currently-playing"


def get_env_or_input(key, prompt):
    v = os.environ.get(key)
    if v:
        return v
    # ask user
    return input(prompt).strip()


def manual_flow(sp_oauth):
    """Manual flow: print URL -> user opens -> paste redirected URL -> exchange code."""
    auth_url = sp_oauth.get_authorize_url()
    print("\nOpen this URL in your browser and login (copy the whole redirected URL):\n")
    print(auth_url, "\n")
    try:
        webbrowser.open(auth_url)
    except Exception:
        pass
    redirected = input("After login, paste the full redirected URL here: ").strip()
    code = sp_oauth.parse_response_code(redirected)
    if not code:
        print("Could not parse a code from the URL you pasted. Make sure it contains '?code=...'")
        return None
    try:
        token_info = sp_oauth.get_access_token(code)
    except Exception as e:
        print("Token exchange failed:", e)
        return None
    if not token_info:
        print("No token_info returned.")
        return None
    token = token_info.get("access_token") if isinstance(token_info, dict) else token_info
    return Spotify(auth=token)


def automatic_flow(sp_oauth):
    """Automatic flow: use Spotify(auth_manager=sp_oauth) which opens browser and manages tokens."""
    try:
        sp = Spotify(auth_manager=sp_oauth)
        return sp
    except Exception as e:
        # Some environments (Colab, headless) can't run the local callback server.
        print("Automatic flow failed or is unsupported in this environment. Falling back to manual flow.")
        # print stack trace for debugging (optional)
        traceback.print_exc()
        return None


def main():
    print("Spotify OAuth helper — will try automatic auth, then manual fallback.\n")

    client_id = get_env_or_input("SPOTIPY_CLIENT_ID", "SPOTIPY_CLIENT_ID: ")
    client_secret = get_env_or_input("SPOTIPY_CLIENT_SECRET", "SPOTIPY_CLIENT_SECRET: ")
    redirect_uri = get_env_or_input("SPOTIPY_REDIRECT_URI", "SPOTIPY_REDIRECT_URI (e.g. http://localhost:8888/callback): ")

    # put into env for Spotipy to pick up (also allows SpotifyOAuth to read them)
    os.environ["SPOTIPY_CLIENT_ID"] = client_id
    os.environ["SPOTIPY_CLIENT_SECRET"] = client_secret
    os.environ["SPOTIPY_REDIRECT_URI"] = redirect_uri

    sp_oauth = SpotifyOAuth(scope=SCOPE, show_dialog=True)

    # Try automatic first
    sp = automatic_flow(sp_oauth)
    if sp is None:
        # manual fallback
        sp = manual_flow(sp_oauth)

    if sp is None:
        print("\nAuthentication failed. Try checking:")
        print("- That client_id/client_secret/redirect_uri match the Spotify Dashboard entry exactly.")
        print("- That the Redirect URI in the Dashboard equals the SPOTIPY_REDIRECT_URI you entered.")
        print("- That you copy the full redirected URL including ?code=... when using manual flow.")
        sys.exit(1)

    # quick test
    try:
        cur = sp.current_playback()
        print("\nAuthenticated successfully.")
        print("Current playback (may be None if no active device):")
        print(cur)
    except Exception as e:
        print("\nAuthenticated but calling the API failed (maybe no active device):", e)

    # If you want to use this sp instance in another module, you can return it or save tokens as needed.
    # For now the script exits.
    return 0


if __name__ == "__main__":
    sys.exit(main())
