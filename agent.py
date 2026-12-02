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
    return prof


def score(prof):
    """Rule-based risk flags. Each flag names the data point that triggered it."""
    flags = []
    oc = prof.get("onchain") or {}
    holders = prof.get("holders") or []
    cats = " ".join(prof.get("categories") or []).lower()
    is_stable = "stablecoin" in cats

    # A stablecoin is *supposed* to keep mint authority: supply has to grow with
    # demand. Same for freeze authority, which is how issuers block sanctioned
    # addresses. So for stablecoins these are context, not red flags.
    if oc.get("mint_authority"):
        flags.append(("LOW" if is_stable else "HIGH", "Mint authority is still live",
                      f"`{oc['mint_authority']}` can mint new supply at will."
                      + (" Expected for a stablecoin, but it is a centralisation point." if is_stable else ""),
                      "mint account"))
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
            if share >= 50:
                flags.append(("HIGH", "Top 10 accounts hold most of the supply",
                              f"{share:.1f}% of supply sits in the 10 largest token accounts.", "largest token accounts"))
            elif share >= 25:
                flags.append(("MEDIUM", "Concentrated holder base",
                              f"{share:.1f}% of supply sits in the 10 largest token accounts.", "largest token accounts"))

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
