# Solana Token Due-Diligence Agent

![tests](https://github.com/qhuanwrites/longtail-agent/actions/workflows/tests.yml/badge.svg)

Give it a ticker or a Solana mint address. It writes a one-page memo where **every
number is linked to the exact API call that produced it** — no invented figures,
no "trust me" summaries.

Built for the [Long Tail hackathon](https://superteam.fun/earn/hackathon/long-tail)
(AI Agents track).

```
$ python agent.py BONK
# Due diligence: Bonk (BONK)
**Verdict: CAUTION** — 1 flag(s), 0 high severity.
...
| Price | $0.00000216 |
| Market-cap rank | 157 |
| Mint authority | **none (revoked)** |
| Top-10 share of supply | 40.6% |
```

## Try it in the browser

**[Token Check](https://qhuanwrites.github.io/longtail-agent/)** — the same idea as a
one-page web app. Paste a Solana token address, get a plain answer before you swap:
liquidity, market cap, 24h volume, and whether the creator can still mint or freeze
your tokens. No wallet, no sign-up.

![Token Check](tokencheck.png)

It runs entirely in the browser: Coingecko for price and size, GeckoTerminal for
pool liquidity, and a Solana mainnet read for the mint and freeze authorities.

## The long tail, scanned daily

**[Long tail risk scan](https://qhuanwrites.github.io/longtail-agent/longtail.html)** —
60 Solana tokens from the Coingecko universe, each one checked on-chain for live mint
authority, freeze authority and real holder concentration (DEX pools and staked
balances are subtracted first). The page is rebuilt every morning by
[this workflow](.github/workflows/longtail.yml), so the numbers are never stale.

```
$ python longtail.py --limit 60 --out longtail.html --json-out longtail.json
  1 USDT       MEDIUM flags=3
  2 USDC       LOW    flags=3
  3 WBTC       HIGH   flags=4
```

## Why this exists

An LLM asked "is this token safe?" will happily invent a liquidity number. For
money decisions that is worse than useless. This agent inverts the flow: it
**fetches first, then writes**, and it keeps a provenance log of every request so
the memo can cite the source next to each figure. If a call fails, the field says
`n/a` — it never guesses.

## Quickstart

No dependencies. Python 3.10+ and the standard library only.

```bash
git clone <this repo>
cd longtail-agent
cp .env.example .env          # optional: only needed for a Coingecko key
python agent.py SOL
python agent.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 --out memo.md
python agent.py BONK --json   # also dumps the raw profile to profile.json
```

Without a key it runs on Coingecko's public tier (slower, no onchain endpoints).
With an Analyst/Pro key it also pulls onchain holder data and the GeckoTerminal
trust score.

Exit codes: `0` ok, `2` token not found, `3` Coingecko returned no data.

## How the Coingecko API is used

| Step | Endpoint | What it feeds |
| --- | --- | --- |
| Resolve ticker | `GET /search?query=` | picks the coin id, prefers an exact symbol match |
| Resolve mint | `GET /coins/solana/contract/{address}` | coin id from a Solana mint address |
| Market data | `GET /coins/{id}?market_data=true&tickers=true` | price, mcap, FDV, volume, rank, ATH, 24h/7d/30d change, top venues, spreads |
| History | `GET /coins/{id}/market_chart?days=30` | 30-day price series |
| Onchain holders | `GET /onchain/networks/solana/tokens/{mint}/top_holders` | top-10 concentration |
| Onchain info | `GET /onchain/networks/solana/tokens/{mint}/info` | holder count, GeckoTerminal trust score |

The onchain calls are the reason the holder section exists at all: the same
question answered from a public RPC is rate-limited to death, while Coingecko
returns a ranked holder list with percentages in one call.

## How Solana is used

* **Input**: a Solana mint address is a first-class input, not an afterthought.
* **Onchain reads**: `getAccountInfo` (jsonParsed) on Solana mainnet-beta gives
  supply, decimals, and — the part that matters — whether **mint authority** and
  **freeze authority** are still live. A token whose mint authority is live can be
  inflated at will; that is a hard fact from the chain, not an opinion.
* **Fallback**: `getTokenLargestAccounts` computes concentration directly from
  Solana when no Coingecko key is present.
* **Who is actually holding**: one `getMultipleAccounts` call on the top-10
  addresses tells a real wallet (owned by the System Program) apart from a DEX
  pool vault (a PDA owned by Raydium, Orca, Meteora, Phoenix or Pump.fun), a
  staked balance (Stake program) or a locked allocation (Jupiter's lock
  program). Concentration is then reported twice: the raw top-10 share and the
  share that is actually free to sell.
* **Attribution**: the memo prints the RPC endpoint and the method used.

## Risk rules

Each rule names the data point that fired it, so a human can disagree with the
rule without having to re-derive the number.

| Rule | Severity | Trigger |
| --- | --- | --- |
| Mint authority live | HIGH (MEDIUM if a program holds it, LOW for stablecoins) | `mintAuthority != null` on the mint account |
| Freeze authority live | MEDIUM (LOW for stablecoins) | `freezeAuthority != null` |
| Top-10 concentration | HIGH ≥80%, MEDIUM ≥50%, LOW ≥25% | top-10 share **minus pools, staked and locked balances** |
| Thin trading | MEDIUM | 24h volume < 0.5% of market cap |
| Dilution overhang | MEDIUM | FDV ≥ 3× market cap |
| Sharp drawdown | MEDIUM | 24h change ≤ −25% |
| Unranked | LOW | no market-cap rank |
| No Solana mint | LOW | Coingecko lists no Solana contract |

Stablecoins are treated differently on purpose: an issuer *needs* mint authority
to grow supply, so the same fact is context rather than a red flag.

## Output

The memo has six sections — market snapshot, liquidity and venues, Solana onchain
facts, holder concentration, risk flags, and a numbered source list with the HTTP
status and timestamp of every call. See `bonk.md`, `usdc.md`, `sol.md` and `scan.md` in this repo for real runs.

## Tests

The risk rules are the product, so they are covered by unit tests rather than
eyeballed. Sixteen tests pin down the behaviour that matters: a live mint
authority is HIGH for a normal token but only LOW for a stablecoin, top-10
concentration flips at 25% and 50%, thin volume and dilution overhang fire, and
a missing number renders as `n/a` instead of a guess.

```bash
python -m unittest discover -s tests -v
```

CI runs the same command on every push (`.github/workflows/tests.yml`).

## Layout

```
agent.py         CLI: resolve -> collect -> score -> render
cg.py            Coingecko client, provenance log, optional Credential Manager lookup
solana_rpc.py    Solana JSON-RPC client with retry/backoff
report.py        Markdown memo renderer
creds.py         Optional: read the API key from Windows Credential Manager
```

## Keeping the key out of the repo

The key is read from `COINGECKO_API_KEY` (or `COINGECKO_CRED_TARGET` in Windows
Credential Manager). Nothing is committed; `.env` is git-ignored and
`.env.example` holds placeholders only.

## Attribution

Prices, market data and onchain holder data come from the
[Coingecko API](https://www.coingecko.com/en/api) and are attributed in every
memo. Onchain account reads come from the public Solana mainnet-beta RPC.

Not investment advice.

## Batch mode

One memo is useful; a ranked watchlist is what you actually open every morning.

```bash
python scan.py BONK WIF JUP PYTH
python scan.py --file tokens.txt --out scan.md
```

```
| Token | Verdict | Flags | Price | Market cap | 24h | Top-10 | Mint auth |
| JUP   | AVOID   | 1H/0M | $0.2416 | $802.09M | +0.27% | 64.6% | revoked |
| PYTH  | CAUTION | 0H/1M | $0.0498 | $391.89M | +3.95% | 45.6% | revoked |
| BONK  | CAUTION | 0H/1M | $0.00000215 | $189.27M | -1.30% | 40.6% | revoked |
```

JUP lands at the top of the list not because it is a bad token but because 64.6%
of supply sits in ten accounts — exactly the kind of thing a screenshot-free
"looks fine to me" review misses.

## Screenshots

| | |
| --- | --- |
| ![single memo](screenshot-memo.png) | ![batch scan](screenshot-scan.png) |
| One token, full memo | Watchlist scan |
