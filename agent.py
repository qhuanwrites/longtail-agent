"""Solana token due-diligence agent.

    python agent.py SOL
    python agent.py EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v --out memo.md

Every number in the memo is produced by a recorded API call; the memo prints the
exact URL next to the figure. Nothing is estimated or invented.
"""
import argparse
import re
import sys

from cg import Coingecko
from solana_rpc import Solana
import report

B58 = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")

PROGRAM_LABELS = {
    # DEX pools: a vault owned by one of these is liquidity, not a holder
    "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8": "Raydium pool",
    "CAMMCzo5YL8w4VFF8KVHrK22GGUsp5VTaW7grrKgrWqK": "Raydium CLMM pool",
    "CPMMoo8L3F4NbTegBCKVNunggL7H1ZpdTHKxQB5qKP1C": "Raydium CPMM pool",
    "whirLbMiicVdio4qvUfM5KAg6Ct8VwpYzGff3uctyCc": "Orca pool",
    "LBUZKhRxPF3XUpBCjp4YzTKgLccjZhTSDM9YuVaPwxo": "Meteora DLMM pool",
    "Eo7WjKq67rjJQSZxS6z3YkapzY3eMj6Xy8X5EQVn5UaB": "Meteora pool",
    "PhoeNiXZ8ByJGLkxNfZRnkUfjvmuYqLR89jjFHGqdXY": "Phoenix pool",
    "6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P": "Pump.fun curve",
    "pAMMBay6oceH9fJKBRHGP5D4bD4sWpmSwMn52FMfXEA": "Pump.fun pool",
    # supply that cannot be sold today
    "Stake11111111111111111111111111111111111111": "staked",
    "LocpQgucEQHbqNABEYvBvwhwnMiNnamsoPAaHkLqQ": "locked (Jupiter)",
}
AMM_PROGRAMS = {k: v for k, v in PROGRAM_LABELS.items() if "pool" in v or "curve" in v}
SYSTEM_PROGRAM = "11111111111111111111111111111111"


def annotate_holders(sol, holders):
    """Mark holders that are DEX pool vaults.

    Coingecko's top-holders endpoint returns wallet addresses (not token
    accounts), so one getMultipleAccounts call is enough: a normal wallet is
    owned by the System Program, a pool vault is a PDA owned by an AMM program.
    """
    if not holders:
        return
    top = holders[:10]
    vals, _ = sol.accounts([h.get("address") for h in top], "holder accounts")
    for h, v in zip(top, vals or []):
        prog = (v or {}).get("owner")
        h["owner_program"] = prog
        if prog == SYSTEM_PROGRAM:
            h["kind"] = "wallet"
        elif prog in PROGRAM_LABELS:
            h["kind"] = PROGRAM_LABELS[prog]
        elif prog:
            h["kind"] = "program-held"
        else:
            h["kind"] = "unknown"
        h["is_pool"] = prog in AMM_PROGRAMS
        if h["is_pool"]:
            h["pool_name"] = AMM_PROGRAMS[prog]


def annotate_mint_authority(sol, prof):
    """A mint authority owned by a program (a PDA) is not a one-key rug switch."""
    ma = (prof.get("onchain") or {}).get("mint_authority")
    if not ma:
        return
    vals, _ = sol.accounts([ma], "mint authority account")
    try:
        owner = vals[0]["owner"]
    except Exception:
        return
    if owner and owner != SYSTEM_PROGRAM:
        prof["mint_authority_program"] = owner


def resolve(cg, query):
    """Turn a ticker or a Solana mint address into a Coingecko coin id."""
    if B58.match(query):
        data, rec = cg.get(f"/coins/solana/contract/{query}",
                           {"localization": "false", "tickers": "false",
                            "market_data": "true", "community_data": "false",
                            "developer_data": "false"},
                           label="resolve Solana mint")
        if data and data.get("id"):
            return data["id"], "solana_mint", rec, data
        return None, "solana_mint", rec, None

    data, rec = cg.get("/search", {"query": query}, label="search ticker")
    coins = (data or {}).get("coins") or []
    if not coins:
        return None, "ticker", rec, None
    exact = [c for c in coins if c.get("symbol", "").lower() == query.lower()]
    ranked = sorted(exact or coins, key=lambda c: c.get("market_cap_rank") or 10**9)
    return ranked[0]["id"], "ticker", rec, None


def collect(cg, sol, coin_id, mint_hint=None):
    prof = {"coin_id": coin_id}

    coin, rec_coin = cg.get(f"/coins/{coin_id}",
                            {"localization": "false", "tickers": "true",
                             "market_data": "true", "community_data": "false",
                             "developer_data": "false", "sparkline": "false"},
                            label="coin detail")
    if not coin:
        return None
    md = coin.get("market_data") or {}
    prof.update({
        "name": coin.get("name"), "symbol": (coin.get("symbol") or "").upper(),
        "categories": [c for c in (coin.get("categories") or []) if c][:6],
        "platforms": coin.get("platforms") or {},
        "price": (md.get("current_price") or {}).get("usd"),
        "mcap": (md.get("market_cap") or {}).get("usd"),
        "fdv": (md.get("fully_diluted_valuation") or {}).get("usd"),
        "volume": (md.get("total_volume") or {}).get("usd"),
        "rank": coin.get("market_cap_rank"),
        "ath": (md.get("ath") or {}).get("usd"),
        "ath_change": (md.get("ath_change_percentage") or {}).get("usd"),
        "chg": {k: (md.get("price_change_percentage_%s" % k)) for k in ("24h", "7d", "30d")},
        "high_24h": (md.get("high_24h") or {}).get("usd"),
        "low_24h": (md.get("low_24h") or {}).get("usd"),
    })

    # venues / liquidity
    tickers = coin.get("tickers") or []
    prof["venues"] = len(tickers)
    prof["top_venues"] = [
        {"name": t.get("market", {}).get("name"),
         "pair": f"{t.get('base')}/{t.get('target')}",
         "volume": (t.get("converted_volume") or {}).get("usd"),
         "spread": t.get("bid_ask_spread_percentage")}
        for t in sorted(tickers, key=lambda t: -((t.get("converted_volume") or {}).get("usd") or 0))[:5]
    ]

    # 30 day history
    chart, rec_chart = cg.get(f"/coins/{coin_id}/market_chart",
                              {"vs_currency": "usd", "days": "30", "interval": "daily"},
                              label="30d price history")
    prices = (chart or {}).get("prices") or []
    prof["history_points"] = len(prices)
    if prices:
        prof["price_30d_ago"] = prices[0][1]
        prof["price_now"] = prices[-1][1]

    # Solana onchain half
    mint = mint_hint or (prof["platforms"].get("solana"))
    prof["mint"] = mint
    if mint:
        info, rec_mint = sol.mint_info(mint)
        prof["onchain"] = info

        # Holder data: Coingecko onchain first (needs an API key), Solana RPC as
        # the keyless fallback. Public RPC rate-limits getTokenLargestAccounts
        # hard, so the fallback is best-effort.
        holders, rec_hold = None, None
        if cg.api_key:
            data, rec = cg.get(f"/onchain/networks/solana/tokens/{mint}/top_holders",
                               {"page": "1"}, label="top holders (onchain)")
            attrs = (((data or {}).get("data") or {}).get("attributes") or {})
            rows = attrs.get("holders") or []
            if rows:
                holders = [{"address": r.get("address"),
                            "ui": r.get("amount"),
                            "amount_raw": r.get("amount"),
                            "pct": r.get("percentage"),
                            "label": r.get("label")}
                           for r in rows]
                rec_hold = rec
                prof["holders_updated_at"] = attrs.get("last_updated_at")

            info_data, rec_info = cg.get(f"/onchain/networks/solana/tokens/{mint}/info",
                                         {}, label="token info (onchain)")
            ia = (((info_data or {}).get("data") or {}).get("attributes") or {})
            if ia:
                prof["onchain_info"] = {k: ia.get(k) for k in
                                        ("name", "symbol", "decimals", "holders",
                                         "gt_score", "total_supply", "price_usd")}
        if not holders:
            holders, rec_hold = sol.largest_accounts(mint)
        prof["holders"] = holders
        prof["holder_call"] = rec_hold
        annotate_holders(sol, holders)
        annotate_mint_authority(sol, prof)
    return prof


def score(prof):
    """Rule-based risk flags. Each flag names the data point that triggered it."""
    flags = []
    oc = prof.get("onchain") or {}
    holders = prof.get("holders") or []
    cats = " ".join(prof.get("categories") or []).lower()
    is_stable = "stablecoin" in cats
    is_wrapped = "wrapped" in cats

    # A stablecoin is *supposed* to keep mint authority: supply has to grow with
    # demand. Same for freeze authority, which is how issuers block sanctioned
    # addresses. So for stablecoins these are context, not red flags.
    if oc.get("mint_authority"):
        ma = oc["mint_authority"]
        prog = prof.get("mint_authority_program")
        if is_stable:
            lvl, extra = "LOW", " Expected for a stablecoin, but it is a centralisation point."
        elif prog:
            lvl, extra = "MEDIUM", (f" It is held by a program (`{prog}`), not a personal wallet: "
                                    "still a risk, but not a one-key rug.")
        else:
            lvl, extra = "HIGH", ""
        flags.append((lvl, "Mint authority is still live",
                      f"`{ma}` can mint new supply at will." + extra, "mint account"))
    if oc.get("freeze_authority"):
        flags.append(("LOW" if is_stable else "MEDIUM", "Freeze authority is still live",
                      f"`{oc['freeze_authority']}` can freeze holder accounts."
                      + (" Normal for a regulated issuer; it can still freeze your balance." if is_stable else ""),
                      "mint account"))

    supply = oc.get("supply_raw")
    if holders:
        share = None
        try:
            if holders[0].get("pct") is not None:
                share = sum(float(h.get("pct") or 0) for h in holders[:10])
            elif supply:
                top10 = sum(int(h["amount_raw"]) for h in holders[:10])
                share = top10 / int(supply) * 100
        except Exception:
            share = None
        if share is not None:
            prof["top10_share"] = share
            pool_share = 0.0
            locked_share = 0.0
            try:
                pool_share = sum(float(h.get("pct") or 0) for h in holders[:10] if h.get("is_pool"))
                locked_share = sum(float(h.get("pct") or 0) for h in holders[:10]
                                   if h.get("kind") in ("staked", "locked (Jupiter)"))
                annotated = any(h.get("kind") for h in holders[:10])
                effective = (sum(float(h.get("pct") or 0) for h in holders[:10]
                                 if h.get("kind") == "wallet")
                             if annotated else max(share - pool_share, 0.0))
            except Exception:
                effective = max(share - pool_share, 0.0)
            prof["top10_pool_share"] = pool_share
            prof["top10_locked_share"] = locked_share
            prof["top10_effective"] = effective
            parts = []
            if pool_share:
                parts.append(f"{pool_share:.1f} pts are DEX pools")
            if locked_share:
                parts.append(f"{locked_share:.1f} pts are staked/locked")
            note = (f" ({', '.join(parts)}, so freely sellable holder share is {effective:.1f}%)"
                    if parts else "")
            if effective >= 80:
                lvl = "LOW" if (is_stable or is_wrapped) else "HIGH"
                why = (" Expected for a stablecoin: issuer and treasury wallets hold the float."
                       if is_stable else
                       " Expected for a wrapped asset: the custodian holds the backing." if is_wrapped else "")
                flags.append((lvl, "Top 10 accounts hold most of the supply",
                              f"{effective:.1f}% of supply sits in the 10 largest non-pool accounts{note}.{why}",
                              "largest token accounts"))
            elif effective >= 50:
                lvl = "LOW" if (is_stable or is_wrapped) else "MEDIUM"
                flags.append((lvl, "Concentrated holder base",
                              f"{effective:.1f}% of supply sits in the 10 largest non-pool accounts{note}.",
                              "largest token accounts"))
            elif effective >= 25:
                flags.append(("LOW", "Notable holder concentration",
                              f"{effective:.1f}% of supply sits in the 10 largest non-pool accounts{note}.",
                              "largest token accounts"))

    mcap, vol, fdv = prof.get("mcap"), prof.get("volume"), prof.get("fdv")
    if mcap and vol is not None and mcap > 0:
        ratio = vol / mcap * 100
        prof["vol_mcap"] = ratio
        if ratio < 0.5:
            flags.append(("MEDIUM", "Thin trading relative to market cap",
                          f"24h volume is {ratio:.2f}% of market cap.", "coin detail"))
    if mcap and fdv and mcap > 0 and fdv / mcap >= 3:
        flags.append(("MEDIUM", "Large dilution overhang",
                      f"FDV is {fdv / mcap:.1f}x market cap.", "coin detail"))

    chg24 = (prof.get("chg") or {}).get("24h")
    if chg24 is not None and chg24 <= -25:
        flags.append(("MEDIUM", "Sharp 24h drawdown", f"Price is {chg24:.1f}% over 24h.", "coin detail"))
    if prof.get("rank") is None:
        flags.append(("LOW", "Not ranked by market cap",
                      "Coingecko has no market-cap rank for this asset.", "coin detail"))
    if not prof.get("mint"):
        flags.append(("LOW", "No Solana mint found",
                      "Coingecko lists no Solana contract for this asset.", "coin detail"))
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    flags.sort(key=lambda f: order[f[0]])
    return flags


def main(argv=None):
    ap = argparse.ArgumentParser(description="Solana token due-diligence agent (Coingecko + Solana RPC)")
    ap.add_argument("token", help="ticker (SOL) or Solana mint address")
    ap.add_argument("--out", help="write the memo to this file instead of stdout")
    ap.add_argument("--json", action="store_true", help="also dump the raw profile as JSON")
    args = ap.parse_args(argv)

    cg = Coingecko()
    sol = Solana()

    coin_id, how, rec, pre = resolve(cg, args.token)
    if not coin_id:
        print(f"could not resolve {args.token!r} (source: {rec['url']})", file=sys.stderr)
        return 2

    mint_hint = args.token if how == "solana_mint" else None
    prof = collect(cg, sol, coin_id, mint_hint)
    if not prof:
        print("coingecko returned no data for this asset", file=sys.stderr)
        return 3

    prof["query"] = args.token
    prof["resolved_by"] = how
    prof["flags"] = score(prof)
    prof["sources"] = cg.calls + sol.calls

    memo = report.render(prof)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(memo)
        print(f"memo written to {args.out} ({len(memo)} chars, {len(prof['sources'])} API calls)")
    else:
        print(memo)

    if args.json:
        import json
        with open("profile.json", "w", encoding="utf-8") as f:
            json.dump(prof, f, indent=2, default=str)
        print("raw profile written to profile.json", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
