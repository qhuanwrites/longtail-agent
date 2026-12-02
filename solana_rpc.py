"""Minimal Solana JSON-RPC client (stdlib only).

Used for the onchain half of the due-diligence memo:
  * mint account  -> supply, decimals, mint authority, freeze authority
  * largest token accounts -> holder concentration
  * account owners -> tells a real holder apart from a DEX pool vault
No third-party SDK, no API key: the public mainnet-beta endpoint is enough.
Public endpoints rate-limit aggressively, so every call retries with backoff.
"""
import json
import os
import time
import urllib.error
import urllib.request

DEFAULT_RPC = os.environ.get("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com")


class Solana:
    def __init__(self, rpc_url=None, timeout=30, retries=4):
        self.rpc_url = rpc_url or DEFAULT_RPC
        self.timeout = timeout
        self.retries = retries
        self.calls = []

    def _once(self, payload):
        req = urllib.request.Request(self.rpc_url, data=payload,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            return r.status, json.loads(r.read().decode())

    def _rpc(self, method, params, label):
        rec = {"label": label, "method": method, "rpc": self.rpc_url,
               "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "status": None, "error": None, "attempts": 0}
        payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        body = None
        for attempt in range(1, self.retries + 1):
            rec["attempts"] = attempt
            try:
                status, body = self._once(payload)
                rec["status"] = status
                if "error" in body:
                    code = body["error"].get("code")
                    rec["error"] = str(body["error"])[:200]
                    if code == 429 and attempt < self.retries:
                        time.sleep(1.5 * attempt)
                        continue
                    break
                rec["error"] = None
                break
            except urllib.error.HTTPError as e:
                rec["status"] = e.code
                rec["error"] = f"HTTP {e.code}"
                if e.code in (429, 500, 502, 503) and attempt < self.retries:
                    time.sleep(1.5 * attempt)
                    continue
                break
            except Exception as e:
                rec["error"] = f"{type(e).__name__}: {e}"
                if attempt < self.retries:
                    time.sleep(1.5 * attempt)
                    continue
                break
        self.calls.append(rec)
        return (body or {}).get("result"), rec

    def mint_info(self, mint):
        res, rec = self._rpc("getAccountInfo", [mint, {"encoding": "jsonParsed"}], "mint account")
        try:
            info = res["value"]["data"]["parsed"]["info"]
            return {
                "decimals": info.get("decimals"),
                "supply_raw": info.get("supply"),
                "mint_authority": info.get("mintAuthority"),
                "freeze_authority": info.get("freezeAuthority"),
                "is_initialized": info.get("isInitialized"),
            }, rec
        except Exception:
            return None, rec

    def largest_accounts(self, mint):
        res, rec = self._rpc("getTokenLargestAccounts", [mint], "largest token accounts")
        try:
            rows = [{"address": v["address"], "amount_raw": v["amount"], "ui": v.get("uiAmountString")}
                    for v in res["value"]]
            return rows, rec
        except Exception:
            return None, rec

    def accounts(self, addresses, label="accounts"):
        """getMultipleAccounts -> list of account objects (or None), same order."""
        if not addresses:
            return [], None
        res, rec = self._rpc("getMultipleAccounts", [list(addresses), {"encoding": "jsonParsed"}], label)
        return (res or {}).get("value") or [], rec
