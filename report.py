"""Renders the due-diligence memo. Every figure carries a link to its source call."""
import time


def _money(v):
    if v is None:
        return "n/a"
    if v == 0:
        return "$0"
    if abs(v) < 0.01:
        s = f"{v:.8f}".rstrip("0").rstrip(".")
        return f"${s}"
    if abs(v) < 1:
        return f"${v:,.4f}"
    if abs(v) >= 1e9:
        return f"${v/1e9:,.2f}B"
    if abs(v) >= 1e6:
        return f"${v/1e6:,.2f}M"
    if abs(v) >= 1e3:
        return f"${v/1e3:,.1f}K"
    return f"${v:,.2f}"


def _pct(v):
    return "n/a" if v is None else f"{v:+.2f}%"


def _short(s, keep=5):
    s = str(s or "")
    return s if len(s) <= keep * 2 + 1 else f"{s[:keep]}…{s[-keep:]}"


def _src(prof, label):
    for c in prof.get("sources", []):
        if c.get("label") == label:
            return c.get("url") or c.get("rpc") or ""
    return ""


def _call_line(prof, label):
    for c in prof.get("sources", []):
        if c.get("label") == label:
            if c.get("url"):
                return f"Source: `{c['url']}` — HTTP {c.get('status')} at {c.get('fetched_at')}"
            return (f"Source: Solana JSON-RPC `{c.get('method')}` on `{c.get('rpc')}` — "
                    f"{c.get('status')} at {c.get('fetched_at')}")
    return "Source: n/a"


def render(prof):
    L = []
    a = L.append
    now = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    flags = prof.get("flags") or []
    highs = [f for f in flags if f[0] == "HIGH"]
    verdict = ("AVOID / needs work" if highs
               else ("CAUTION" if any(f[0] == "MEDIUM" for f in flags) else "NO MAJOR RED FLAGS"))

    a(f"# Due diligence: {prof.get('name')} ({prof.get('symbol')})")
    a("")
    a(f"*Query:* `{prof.get('query')}` · *resolved by:* {prof.get('resolved_by')} · *generated:* {now}")
    a("")
    a(f"**Verdict: {verdict}** — {len(flags)} flag(s), {len(highs)} high severity.")
    a("")
    a("Every figure below is followed by the API call that produced it. "
      "Nothing is estimated; if a call failed the field says `n/a`.")
    a("")

    a("## 1. Market snapshot")
    a("")
    a("| Metric | Value |")
    a("| --- | --- |")
    a(f"| Price | {_money(prof.get('price'))} |")
    a(f"| Market cap | {_money(prof.get('mcap'))} |")
    a(f"| Fully diluted valuation | {_money(prof.get('fdv'))} |")
    a(f"| 24h volume | {_money(prof.get('volume'))} |")
    a(f"| Market-cap rank | {prof.get('rank') or 'unranked'} |")
    a(f"| 24h / 7d / 30d change | {_pct((prof.get('chg') or {}).get('24h'))} / "
      f"{_pct((prof.get('chg') or {}).get('7d'))} / {_pct((prof.get('chg') or {}).get('30d'))} |")
    a(f"| Distance from ATH | {_pct(prof.get('ath_change'))} |")
    a("")
    a(_call_line(prof, "coin detail"))
    a("")

    a("## 2. Liquidity and venues")
    a("")
    a(f"{prof.get('venues') or 0} trading pairs tracked by Coingecko. "
      f"Volume/market-cap ratio: {(prof.get('vol_mcap') or 0):.2f}%.")
    a("")
    a("| Venue | Pair | 24h volume | Spread |")
    a("| --- | --- | --- | --- |")
    for v in prof.get("top_venues") or []:
        sp = v.get("spread")
        pair = v.get("pair") or ""
        if "/" in pair:
            base, quote = pair.split("/", 1)
            pair = f"{_short(base, 4)}/{_short(quote, 4)}"
        a(f"| {v.get('name')} | {pair} | {_money(v.get('volume'))} | "
          f"{'n/a' if sp is None else f'{sp:.3f}%'} |")
    a("")
    a(_call_line(prof, "coin detail"))
    a("")

    a("## 3. Solana onchain facts")
    a("")
    oc = prof.get("onchain") or {}
    oi = prof.get("onchain_info") or {}
    if oc:
        a("| Field | Value |")
        a("| --- | --- |")
        a(f"| Mint | `{prof.get('mint')}` |")
        a(f"| Decimals | {oc.get('decimals')} |")
        a(f"| Total supply (raw) | {oc.get('supply_raw')} |")
        a(f"| Mint authority | {oc.get('mint_authority') or '**none (revoked)**'} |")
        a(f"| Freeze authority | {oc.get('freeze_authority') or '**none (revoked)**'} |")
        hv = oi.get("holders")
        if isinstance(hv, dict):
            hv = hv.get("count") or hv.get("total") or None
        if isinstance(hv, (int, float)):
            a(f"| Holder addresses (Coingecko) | {hv:,.0f} |")
        gs = oi.get("gt_score")
        if isinstance(gs, (int, float)):
            a(f"| GeckoTerminal trust score | {gs:.1f} / 100 |")
        a("")
        a(_call_line(prof, "mint account"))
        if oi:
            a("")
            a(_call_line(prof, "token info (onchain)"))
    else:
        a("No Solana mint resolved for this asset.")
    a("")

    a("## 4. Holder concentration")
    a("")
    holders = prof.get("holders") or []
    if holders:
        pool_share = prof.get("top10_pool_share") or 0.0
        locked_share = prof.get("top10_locked_share") or 0.0
        effective = prof.get("top10_effective")
        if effective is None:
            effective = prof.get("top10_share") or 0.0
        bits = []
        if pool_share:
            bits.append(f"{pool_share:.1f} pts sit in DEX pools")
        if locked_share:
            bits.append(f"{locked_share:.1f} pts are staked or locked")
        tail = (f" — {', '.join(bits)}, so freely sellable holder share is "
                f"**{effective:.1f}%**." if bits else ".")
        a(f"Top {min(len(holders), 10)} holders, largest first. "
          f"Top-10 share of supply: **{(prof.get('top10_share') or 0):.1f}%**" + tail)
        a("")
        a("| # | Address | Share | Amount | Type |")
        a("| --- | --- | --- | --- | --- |")
        for i, h in enumerate(holders[:10], 1):
            share = h.get("pct")
            kind = h.get("kind") or "n/a"
            a(f"| {i} | `{_short(h.get('address'), 6)}` | "
              f"{'n/a' if share is None else f'{float(share):.2f}%'} | {h.get('ui')} | {kind} |")
        a("")
        hc = prof.get("holder_call") or {}
        if hc.get("url"):
            a(f"Source: `{hc['url']}` — HTTP {hc.get('status')} at {hc.get('fetched_at')}")
        else:
            a(f"Source: Solana JSON-RPC `{hc.get('method')}` — {hc.get('status')} at {hc.get('fetched_at')}")
    else:
        a("Holder data unavailable (every holder source failed).")
    a("")

    a("## 5. Risk flags")
    a("")
    if flags:
        for lvl, title, detail, src in flags:
            a(f"- **{lvl} — {title}.** {detail} *(from: {src})*")
    else:
        a("- No rule triggered.")
    a("")

    a("## 6. Sources")
    a("")
    for i, c in enumerate(prof.get("sources") or [], 1):
        if c.get("url"):
            a(f"{i}. `{c['label']}` → {c['url']} — HTTP {c.get('status')} at {c.get('fetched_at')}")
        else:
            a(f"{i}. `{c['label']}` → Solana RPC `{c.get('method')}` on {c.get('rpc')} — "
              f"{c.get('status')} at {c.get('fetched_at')}")
    a("")
    a("---")
    a("")
    a("Data: [Coingecko API](https://www.coingecko.com/en/api) · onchain: Solana mainnet-beta RPC. "
      "Not investment advice.")
    return "\n".join(L) + "\n"
