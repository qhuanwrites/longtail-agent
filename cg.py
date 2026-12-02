"""Coingecko API client with provenance tracking.

Every request is recorded so the final memo can link each number back to the
exact endpoint that produced it. That is the whole point of the agent: no
invented figures, every claim traceable.
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

PRO_BASE = "https://pro-api.coingecko.com/api/v3"
PUBLIC_BASE = "https://api.coingecko.com/api/v3"


def _key_from_store():
    """Optional: pull the key from Windows Credential Manager instead of a file."""
    try:
        import creds
        return creds.get(os.environ.get("COINGECKO_CRED_TARGET", "Coingecko/Hackathon/APIKey")) or ""
    except Exception:
        return ""


class Coingecko:
    def __init__(self, api_key=None, plan=None, timeout=30):
        if api_key is None:
            api_key = os.environ.get("COINGECKO_API_KEY", "") or _key_from_store()
        self.api_key = (api_key or "").strip()
        self.plan = (plan or os.environ.get("COINGECKO_PLAN", "")).strip().lower()
        if not self.plan:
            self.plan = "pro" if self.api_key else "public"
        self.timeout = timeout
        self.calls = []          # provenance log
        self._cache = {}

    # -- transport ---------------------------------------------------------
    @property
    def base(self):
        return PRO_BASE if self.plan == "pro" else PUBLIC_BASE

    def _headers(self):
        h = {"accept": "application/json", "user-agent": "solana-dd-agent/1.0"}
        if self.api_key:
            h["x-cg-pro-api-key" if self.plan == "pro" else "x-cg-demo-api-key"] = self.api_key
        return h

    def get(self, path, params=None, label=None):
        """GET a Coingecko path. Returns (data, call_record). Never raises on 4xx."""
        params = params or {}
        qs = urllib.parse.urlencode(params, doseq=True)
        url = f"{self.base}{path}" + (f"?{qs}" if qs else "")
        if url in self._cache:
            return self._cache[url], next(c for c in self.calls if c["url"] == url)

        rec = {"label": label or path, "url": url, "status": None, "error": None,
               "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        data = None
        try:
            req = urllib.request.Request(url, headers=self._headers())
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                rec["status"] = r.status
                data = json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            rec["status"] = e.code
            rec["error"] = f"HTTP {e.code}"
            try:
                rec["body"] = e.read().decode()[:300]
            except Exception:
                pass
        except Exception as e:                      # network, timeout, bad json
            rec["error"] = f"{type(e).__name__}: {e}"

        self.calls.append(rec)
        self._cache[url] = data
        return data, rec

    # -- convenience -------------------------------------------------------
    def ok(self, data, rec):
        return data is not None and not rec.get("error")
