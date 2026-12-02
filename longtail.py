"""Long-tail scan: score the whole Solana long tail and publish a ranked page.

    python longtail.py --limit 40 --out web/longtail.html

Pulls the top Solana-ecosystem tokens from Coingecko, runs the same due-diligence
path as agent.py on each one, and writes a static HTML page so the result can be
served without a backend. Every row links back to the interactive checker.
"""
import argparse
import html
import json
import sys
import time

from cg import Coingecko
from solana_rpc import Solana
import agent

RISK_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "NONE": 3}


def worst_level(flags):
    lv = [f[0] for f in flags if f and f[0]]
    for name in ("HIGH", "MEDIUM", "LOW"):
        if name in lv:
            return name
    return "NONE"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--out", default="web/longtail.html")
    ap.add_argument("--json-out", default="web/longtail.json")
    args = ap.parse_args(argv)

    cg, sol = Coingecko(), Solana()
    markets, rec = cg.get("/coins/markets", {
        "vs_currency": "usd", "category": "solana-ecosystem", "order": "market_cap_desc",
        "per_page": 250, "page": 1, "sparkline": "false"}, label="markets")
    if not markets:
        print("no markets", rec.get("error"))
        return 1

    plats, _ = cg.get("/coins/list", {"include_platform": "true"}, label="coin list")
    mint_of = {}
    for c in plats or []:
        addr = (c.get("platforms") or {}).get("solana")
        if addr:
            mint_of[c["id"]] = addr

    rows = []
    for m in markets:
        if len(rows) >= args.limit:
            break
        cid = m.get("id")
        mint = mint_of.get(cid)
        if not mint:
            continue
        try:
            prof = agent.collect(cg, sol, cid, mint)
        except Exception as e:
            print("skip", cid, type(e).__name__, str(e)[:80])
            continue
        if not prof:
            continue
        flags = agent.score(prof)
        lvl = worst_level(flags)
        rows.append({
            "id": cid, "symbol": (m.get("symbol") or "").upper(), "name": m.get("name"),
            "price": m.get("current_price"), "mcap": m.get("market_cap"),
            "chg24": m.get("market_cap_change_percentage_24h"),
            "mint": mint, "level": lvl,
            "flags": [{"level": f[0], "title": f[1], "text": f[2]} for f in flags],
            "holders": len(prof.get("holders") or []),
        })
        print(f"{len(rows):3d} {rows[-1]['symbol']:10s} {lvl:6s} flags={len(flags)}")

    rows.sort(key=lambda r: (RISK_ORDER.get(r["level"], 9), -(r["mcap"] or 0)))
    stamp = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    prev = None
    try:
        with open(args.json_out, encoding="utf-8") as f:
            prev = json.load(f)
    except Exception:
        prev = None
    diff = diff_rows(prev, rows)
    with open(args.json_out, "w", encoding="utf-8") as f:
        json.dump({"generated_at": stamp, "rows": rows}, f, ensure_ascii=False, indent=1)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(render(rows, stamp, diff))
    print("wrote", args.out, len(rows), "rows")
    return 0


def diff_rows(prev, rows):
    """Compare this run with the previously published scan."""
    if not prev or not prev.get("rows"):
        return None
    old = {r["symbol"]: r["level"] for r in prev["rows"]}
    new = {r["symbol"]: r["level"] for r in rows}
    order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "NONE": 3}
    moved = [{"symbol": s, "from": old[s], "to": new[s]}
             for s in new if s in old and old[s] != new[s]]
    moved.sort(key=lambda c: (order.get(c["to"], 9), c["symbol"]))
    return {
        "prev_at": prev.get("generated_at"),
        "moved": moved,
        "added": sorted(s for s in new if s not in old),
        "dropped": sorted(s for s in old if s not in new),
    }


def render_changes(diff):
    if diff is None:
        return ""
    cls = {"HIGH": "hi", "MEDIUM": "md", "LOW": "lo", "NONE": "ok"}
    bits = []
    if diff["moved"]:
        items = "".join(
            f'<li><b>{html.escape(c["symbol"])}</b> '
            f'<span class="pill {cls.get(c["from"], "lo")}">{c["from"]}</span>'
            f' <span class="arw">→</span> '
            f'<span class="pill {cls.get(c["to"], "lo")}">{c["to"]}</span></li>'
            for c in diff["moved"][:12])
        bits.append(f'<ul class="chg">{items}</ul>')
    else:
        bits.append('<p class="none">No risk level changed since the last scan.</p>')
    if diff["added"]:
        bits.append('<p class="none">New in the list: '
                    + ", ".join(html.escape(s) for s in diff["added"][:12]) + '</p>')
    if diff["dropped"]:
        bits.append('<p class="none">Dropped out: '
                    + ", ".join(html.escape(s) for s in diff["dropped"][:12]) + '</p>')
    return (f'<div class="box"><h2>Since the last scan '
            f'({html.escape(diff["prev_at"] or "—")})</h2>' + "".join(bits) + '</div>')


def render(rows, stamp, diff=None):
    def money(v):
        if v is None:
            return "—"
        if v >= 1e9:
            return f"${v/1e9:.2f}B"
        if v >= 1e6:
            return f"${v/1e6:.1f}M"
        if v >= 1e3:
            return f"${v/1e3:.0f}K"
        return f"${v:,.0f}"

    trs = []
    for i, r in enumerate(rows, 1):
        top = [f for f in r["flags"] if f["level"] in ("HIGH", "MEDIUM")][:2]
        why = " · ".join(html.escape(f["title"])[:90] for f in top) or "no red flags found"
        chg = r.get("chg24")
        chg_s = "—" if chg is None else f"{chg:+.1f}%"
        cls = {"HIGH": "hi", "MEDIUM": "md", "LOW": "lo", "NONE": "ok"}[r["level"]]
        trs.append(
            f'<tr><td class="n">{i}</td>'
            f'<td><a href="./?mint={r["mint"]}"><b>{html.escape(r["symbol"])}</b></a>'
            f'<div class="nm">{html.escape(r["name"] or "")}</div></td>'
            f'<td class="num">{money(r["price"])}</td>'
            f'<td class="num">{money(r["mcap"])}</td>'
            f'<td class="num">{chg_s}</td>'
            f'<td><span class="pill {cls}">{r["level"]}</span></td>'
            f'<td class="why">{why}</td></tr>')

    cnt = {k: sum(1 for r in rows if r["level"] == k) for k in ("HIGH", "MEDIUM", "LOW", "NONE")}
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Solana long tail risk scan — {len(rows)} tokens checked on-chain</title>
<meta name="description" content="Every Solana token in the Coingecko long tail, checked for mint authority, freeze authority and holder concentration. Updated daily.">
<link rel="canonical" href="https://qhuanwrites.github.io/longtail-agent/longtail.html">
<style>
 body{{margin:0;background:#0b1220;color:#e8eef6;font:15px/1.5 -apple-system,Segoe UI,Roboto,Arial,sans-serif}}
 .wrap{{max-width:1040px;margin:0 auto;padding:32px 20px 60px}}
 h1{{font-size:28px;margin:0 0 6px}} .sub{{color:#8fa3bf;margin:0 0 22px}}
 a{{color:#7cc4ff;text-decoration:none}} a:hover{{text-decoration:underline}}
 table{{width:100%;border-collapse:collapse;font-size:14px}}
 th{{text-align:left;color:#8fa3bf;font-weight:600;padding:8px 6px;border-bottom:1px solid #22304a}}
 td{{padding:9px 6px;border-bottom:1px solid #16233a;vertical-align:top}}
 .num{{text-align:right;font-variant-numeric:tabular-nums}} .n{{color:#5b6b85;width:28px}}
 .nm{{color:#7b8aa3;font-size:12px}}
 .pill{{padding:2px 9px;border-radius:999px;font-size:12px;font-weight:700}}
 .hi{{background:#4a1d24;color:#ff8f9c}} .md{{background:#4a3a1d;color:#ffc46b}}
 .lo{{background:#1d3a4a;color:#7cc4ff}} .ok{{background:#1d4a2c;color:#6ee7a0}}
 .why{{color:#9fb0c8;font-size:13px}}
 .box{{background:#101b2e;border:1px solid #22304a;border-radius:12px;padding:14px 18px;margin:0 0 22px}}
 .box h2{{font-size:15px;margin:0 0 8px;color:#cfe0f5;font-weight:600}}
 .chg{{margin:0;padding-left:18px}} .chg li{{margin:3px 0}}
 .arw{{color:#5b6b85}} .none{{margin:0;color:#8fa3bf;font-size:13px}}
 .sum{{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 20px;font-size:13px;color:#8fa3bf}}
 .sum span b{{color:#e8eef6}}
 .foot{{margin-top:26px;color:#64748b;font-size:13px}}
</style></head><body><div class="wrap">
<h1>Solana long tail risk scan</h1>
<p class="sub">{len(rows)} tokens from the Coingecko Solana universe, checked on-chain for mint authority,
freeze authority and holder concentration. Generated {stamp}. Click a ticker to open the full check.</p>
<div class="sum"><span><b>{cnt['HIGH']}</b> HIGH</span><span><b>{cnt['MEDIUM']}</b> MEDIUM</span><span><b>{cnt['LOW']}</b> LOW</span><span>of <b>{len(rows)}</b> checked</span></div>
{render_changes(diff)}
<table><thead><tr><th></th><th>Token</th><th class="num">Price</th><th class="num">Market cap</th>
<th class="num">24h</th><th>Risk</th><th>Why</th></tr></thead><tbody>
{''.join(trs)}
</tbody></table>
<p class="foot">Data: Coingecko API + Solana mainnet RPC. Risk flags are rule-based, not investment advice.
<a href="./">Run your own check →</a></p>
</div></body></html>"""


if __name__ == "__main__":
    sys.exit(main())
