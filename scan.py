"""Batch mode: score a list of tokens and rank them.

    python scan.py BONK WIF JUP PYTH
    python scan.py --file tokens.txt --out scan.md

Same data path as agent.py, but the output is a ranked table so you can triage a
watchlist instead of reading one memo at a time.
"""
import argparse
import sys
import time

from cg import Coingecko
from solana_rpc import Solana
import agent
import report


def one(cg, sol, token):
    coin_id, how, rec, _ = agent.resolve(cg, token)
    if not coin_id:
        return {"token": token, "error": "not found"}
    prof = agent.collect(cg, sol, coin_id, token if how == "solana_mint" else None)
    if not prof:
        return {"token": token, "error": "no data"}
    prof["query"] = token
    prof["resolved_by"] = how
    prof["flags"] = agent.score(prof)
    prof["sources"] = cg.calls + sol.calls
    return prof


def main(argv=None):
    ap = argparse.ArgumentParser(description="Score several Solana tokens and rank them")
    ap.add_argument("tokens", nargs="*", help="tickers or mint addresses")
    ap.add_argument("--file", help="file with one token per line")
    ap.add_argument("--out", help="write the table to this file")
    args = ap.parse_args(argv)

    tokens = list(args.tokens)
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            tokens += [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
    if not tokens:
        ap.error("give at least one token, or --file")

    cg, sol = Coingecko(), Solana()
    rows, errors = [], []
    for t in tokens:
        prof = one(cg, sol, t)
        if prof.get("error"):
            errors.append((t, prof["error"]))
        else:
            rows.append(prof)
        time.sleep(1.0)          # be polite to the API

    sev = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
    rows.sort(key=lambda p: (-sum(sev[f[0]] for f in p["flags"]), -(p.get("mcap") or 0)))

    L = ["# Watchlist scan", "",
         f"*{len(rows)} tokens scored · {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}*", "",
         "| Token | Verdict | Flags | Price | Market cap | 24h | Top-10 | Mint auth |",
         "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for p in rows:
        highs = sum(1 for f in p["flags"] if f[0] == "HIGH")
        meds = sum(1 for f in p["flags"] if f[0] == "MEDIUM")
        verdict = "AVOID" if highs else ("CAUTION" if meds else "OK")
        oc = p.get("onchain") or {}
        auth = "live" if oc.get("mint_authority") else ("revoked" if oc else "n/a")
        L.append(f"| {p.get('symbol')} | {verdict} | {highs}H/{meds}M | "
                 f"{report._money(p.get('price'))} | {report._money(p.get('mcap'))} | "
                 f"{report._pct((p.get('chg') or {}).get('24h'))} | "
                 f"{(p.get('top10_share') or 0):.1f}% | {auth} |")
    if errors:
        L += ["", "Not scored: " + ", ".join(f"`{t}` ({e})" for t, e in errors)]
    L += ["", "Data: [Coingecko API](https://www.coingecko.com/en/api) · Solana mainnet-beta RPC."]
    out = "\n".join(L) + "\n"

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"scan written to {args.out} ({len(rows)} tokens)")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
