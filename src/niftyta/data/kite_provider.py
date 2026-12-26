"""Zerodha Kite Connect historical candles (read-only; no orders are ever placed here).

Setup (once):
  1. Create a Kite Connect app at https://developers.kite.trade (the historical-data add-on is needed).
  2. Put KITE_API_KEY and KITE_API_SECRET in the environment or in a git-ignored `.env` file.
  3. Each trading day run `scripts/kite_login.py`: Kite tokens expire around 6 AM the next morning.

Plain `requests` is used, so the `kiteconnect` package is not needed.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[3]
TOKEN_FILE = PROJECT_ROOT / "data" / "kite_token.json"      # git-ignored (see .gitignore)
ENV_FILE = PROJECT_ROOT / ".env"
BASE = "https://api.kite.trade"
LOGIN_URL = "https://kite.zerodha.com/connect/login?v=3&api_key={api_key}"

# Longest window Kite returns per request, in days.
MAX_DAYS = {"minute": 60, "3minute": 100, "5minute": 100, "10minute": 100, "15minute": 200,
            "30minute": 200, "60minute": 400, "day": 2000}
BAR_COLUMNS = ["open", "high", "low", "close", "volume", "oi"]


def load_env(path: Path = ENV_FILE) -> None:
    """Load KEY=VALUE lines from .env into os.environ without overriding existing values."""
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))


def credentials() -> tuple[str, str]:
    load_env()
    key, secret = os.environ.get("KITE_API_KEY"), os.environ.get("KITE_API_SECRET")
    if not key or not secret:
        raise RuntimeError("Set KITE_API_KEY and KITE_API_SECRET (environment or .env)")
    return key, secret


def login_url(api_key: str) -> str:
    return LOGIN_URL.format(api_key=api_key)


def extract_request_token(text: str) -> str:
    """Accept either the bare token or the full redirect URL containing ?request_token=..."""
    text = text.strip()
    if "request_token=" in text:
        text = text.split("request_token=", 1)[1].split("&", 1)[0]
    return text


def checksum(api_key: str, request_token: str, api_secret: str) -> str:
    return hashlib.sha256((api_key + request_token + api_secret).encode()).hexdigest()


def create_session(request_token: str, token_file: Path = TOKEN_FILE) -> dict:
    """Exchange the request token for an access token and save it for today."""
    key, secret = credentials()
    resp = requests.post(f"{BASE}/session/token", headers={"X-Kite-Version": "3"}, timeout=30,
                         data={"api_key": key, "request_token": request_token,
                               "checksum": checksum(key, request_token, secret)})
    _raise_for_kite(resp)
    data = resp.json()["data"]
    token_file.parent.mkdir(parents=True, exist_ok=True)
    token_file.write_text(json.dumps({"access_token": data["access_token"], "saved_on": date.today().isoformat(),
                                      "user_id": data.get("user_id")}))
    token_file.chmod(0o600)
    return data


def _raise_for_kite(resp: requests.Response) -> None:
    if resp.ok:
        return
    try:
        msg = resp.json().get("message", resp.text)
    except ValueError:
        msg = resp.text
    raise RuntimeError(f"Kite API {resp.status_code}: {msg}")


def parse_candles(candles: list, symbol: str, interval: str) -> pd.DataFrame:
    """Kite rows are [iso_ts, o, h, l, c, volume(, oi)]. Timestamps become IST wall-clock, naive."""
    rows = []
    for c in candles:
        ts = pd.Timestamp(c[0])
        ts = ts.tz_localize(None) if ts.tzinfo is None else ts.tz_convert("Asia/Kolkata").tz_localize(None)
        rows.append([symbol, interval, ts, *c[1:6], c[6] if len(c) > 6 else None])
    df = pd.DataFrame(rows, columns=["symbol", "interval", "ts", "open", "high", "low", "close", "volume", "oi"])
    if interval == "day":
        df["ts"] = df["ts"].dt.normalize()
    return df.drop_duplicates(["symbol", "interval", "ts"], keep="last").reset_index(drop=True)


def windows(start: date, end: date, interval: str) -> list[tuple[date, date]]:
    """Split [start, end] into chunks within Kite's per-request limit."""
    step = timedelta(days=MAX_DAYS[interval] - 1)
    out, cur = [], start
    while cur <= end:
        stop = min(cur + step, end)
        out.append((cur, stop))
        cur = stop + timedelta(days=1)
    return out


class KiteClient:
    def __init__(self, api_key: str | None = None, access_token: str | None = None,
                 token_file: Path = TOKEN_FILE):
        if api_key is None:
            api_key, _ = credentials()
        if access_token is None:
            if not token_file.exists():
                raise RuntimeError("Not logged in: run scripts/kite_login.py")
            saved = json.loads(token_file.read_text())
            if saved["saved_on"] != date.today().isoformat() and datetime.now().hour >= 6 \
                    or saved["saved_on"] < (date.today() - timedelta(days=1)).isoformat():
                raise RuntimeError("Kite token has expired (they last until about 6 AM): run scripts/kite_login.py")
            access_token = saved["access_token"]
        self.session = requests.Session()
        self.session.headers.update({"X-Kite-Version": "3", "Authorization": f"token {api_key}:{access_token}"})

    def _get(self, path: str, **params) -> requests.Response:
        resp = self.session.get(f"{BASE}{path}", params=params, timeout=60)
        _raise_for_kite(resp)
        return resp

    def instruments(self, exchange: str) -> pd.DataFrame:
        return pd.read_csv(io.StringIO(self._get(f"/instruments/{exchange}").text))

    def find_instrument(self, exchange: str, tradingsymbol: str) -> int:
        df = self.instruments(exchange)
        hit = df[df["tradingsymbol"] == tradingsymbol]
        if hit.empty:
            raise KeyError(f"{tradingsymbol} not found on {exchange}")
        return int(hit.iloc[0]["instrument_token"])

    def nearest_future(self, name: str = "NIFTY", today: date | None = None) -> int:
        """Token of the nearest unexpired NFO future (used for continuous history)."""
        today = today or date.today()
        df = self.instruments("NFO")
        df = df[(df["name"] == name) & (df["instrument_type"] == "FUT")].copy()
        df["expiry"] = pd.to_datetime(df["expiry"]).dt.date
        df = df[df["expiry"] >= today].sort_values("expiry")
        if df.empty:
            raise KeyError(f"No unexpired {name} future in the NFO list")
        return int(df.iloc[0]["instrument_token"])

    def history(self, token: int, symbol: str, interval: str, start: date, end: date,
                continuous: bool = False, oi: bool = False) -> pd.DataFrame:
        """Candles from start to end inclusive, fetched in limit-sized windows.
        continuous=True stitches expired contracts (futures, day interval only)."""
        if interval not in MAX_DAYS:
            raise ValueError(f"interval must be one of {sorted(MAX_DAYS)}")
        if continuous and interval != "day":
            raise ValueError("Kite offers continuous futures at the day interval only")
        frames = []
        for a, b in windows(start, end, interval):
            resp = self._get(f"/instruments/historical/{token}/{interval}",
                             **{"from": f"{a} 00:00:00", "to": f"{b} 23:59:59",
                                "continuous": int(continuous), "oi": int(oi)})
            candles = resp.json()["data"]["candles"]
            if candles:
                frames.append(parse_candles(candles, symbol, interval))
        if not frames:
            return pd.DataFrame(columns=["symbol", "interval", "ts", *BAR_COLUMNS])
        return pd.concat(frames, ignore_index=True).drop_duplicates(["symbol", "interval", "ts"], keep="last")
