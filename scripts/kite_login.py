"""Log in to Zerodha Kite Connect and save today's access token (data/kite_token.json).

Usage: .venv/bin/python scripts/kite_login.py [REQUEST_TOKEN_OR_REDIRECT_URL]
Without an argument it opens the Kite login page; after you log in, paste the URL you are
redirected to (it contains request_token=...).
"""
from __future__ import annotations

import sys
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from niftyta.data import kite_provider as kp  # noqa: E402


def main() -> int:
    key, _ = kp.credentials()
    if len(sys.argv) > 1:
        raw = sys.argv[1]
    else:
        url = kp.login_url(key)
        print("Opening", url)
        webbrowser.open(url)
        raw = input("Paste the redirect URL (or request_token): ")
    data = kp.create_session(kp.extract_request_token(raw))
    print(f"Logged in as {data.get('user_id')}; token saved to {kp.TOKEN_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
