# Due diligence: USDC (USDC)

*Query:* `USDC` · *resolved by:* ticker · *generated:* 2026-12-02 16:29 UTC

**Verdict: NO MAJOR RED FLAGS** — 3 flag(s), 0 high severity.

Every figure below is followed by the API call that produced it. Nothing is estimated; if a call failed the field says `n/a`.

## 1. Market snapshot

| Metric | Value |
| --- | --- |
| Price | $0.9995 |
| Market cap | $68.73B |
| Fully diluted valuation | $68.75B |
| 24h volume | $11.00B |
| Market-cap rank | 5 |
| 24h / 7d / 30d change | -0.01% / -0.00% / -0.01% |
| Distance from ATH | -4.21% |

Source: `https://pro-api.coingecko.com/api/v3/coins/usd-coin?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false` — HTTP 200 at 2026-12-02T16:29:17Z

## 2. Liquidity and venues

100 trading pairs tracked by Coingecko. Volume/market-cap ratio: 16.01%.

| Venue | Pair | 24h volume | Spread |
| --- | --- | --- | --- |
| Binance | USDC/USDT | $1.78B | 0.011% |
| Deribit Spot | BTC/USDC | $547.34M | 0.010% |
| Bullish | BTC/USDC | $443.35M | 0.010% |
| Binance | XRP/USDC | $281.62M | 0.011% |
| Bybit | USDC/USDT | $218.47M | 0.020% |

Source: `https://pro-api.coingecko.com/api/v3/coins/usd-coin?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false` — HTTP 200 at 2026-12-02T16:29:17Z

## 3. Solana onchain facts

| Field | Value |
| --- | --- |
| Mint | `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` |
| Decimals | 6 |
| Total supply (raw) | 8262026194662014 |
| Mint authority | BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG |
| Freeze authority | 7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar |
| Holder addresses (Coingecko) | 9,633,032 |
| GeckoTerminal trust score | 79.2 / 100 |

Source: Solana JSON-RPC `getAccountInfo` on `https://api.mainnet-beta.solana.com` — 200 at 2026-12-02T16:29:18Z

Source: `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/info` — HTTP 200 at 2026-12-02T16:29:18Z

## 4. Holder concentration

Top 10 holders, largest first. Top-10 share of supply: **37.4%**.

| # | Address | Share | Amount | Type |
| --- | --- | --- | --- | --- |
| 1 | `7VHUFJ…or4BmE` | 21.10% | 1744533559.370168 | wallet |
| 2 | `H8BgJg…NX5hss` | 3.84% | 317739577.525 | wallet |
| 3 | `4Dg89g…AE3xvi` | 2.92% | 241628449.336095 | wallet |
| 4 | `DBD8hA…H8ZcFY` | 1.81% | 149993690.853 | program-held |
| 5 | `E1bQJ8…Wx2bux` | 1.63% | 134380393.289626 | program-held |
| 6 | `8DfHuY…cqm8hU` | 1.46% | 120799310.794984 | wallet |
| 7 | `Bc5bth…EsnXHf` | 1.26% | 103984023.981407 | wallet |
| 8 | `8Vkgsa…q8RaJD` | 1.21% | 100347742.782646 | wallet |
| 9 | `AVzP2G…NWQK49` | 1.13% | 93777629.310385 | program-held |
| 10 | `3csuXZ…L51spj` | 1.01% | 83147769.868364 | wallet |

Source: `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/top_holders?page=1` — HTTP 200 at 2026-12-02T16:29:18Z

## 5. Risk flags

- **LOW — Mint authority is still live.** `BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG` can mint new supply at will. Expected for a stablecoin, but it is a centralisation point. *(from: mint account)*
- **LOW — Freeze authority is still live.** `7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar` can freeze holder accounts. Normal for a regulated issuer; it can still freeze your balance. *(from: mint account)*
- **LOW — Notable holder concentration.** 32.8% of supply sits in the 10 largest non-pool accounts. *(from: largest token accounts)*

## 6. Sources

1. `search ticker` → https://pro-api.coingecko.com/api/v3/search?query=USDC — HTTP 200 at 2026-12-02T16:29:17Z
2. `coin detail` → https://pro-api.coingecko.com/api/v3/coins/usd-coin?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false — HTTP 200 at 2026-12-02T16:29:17Z
3. `30d price history` → https://pro-api.coingecko.com/api/v3/coins/usd-coin/market_chart?vs_currency=usd&days=30&interval=daily — HTTP 200 at 2026-12-02T16:29:18Z
4. `top holders (onchain)` → https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/top_holders?page=1 — HTTP 200 at 2026-12-02T16:29:18Z
5. `token info (onchain)` → https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/info — HTTP 200 at 2026-12-02T16:29:18Z
6. `mint account` → Solana RPC `getAccountInfo` on https://api.mainnet-beta.solana.com — 200 at 2026-12-02T16:29:18Z
7. `holder accounts` → Solana RPC `getMultipleAccounts` on https://api.mainnet-beta.solana.com — 200 at 2026-12-02T16:29:19Z
8. `mint authority account` → Solana RPC `getMultipleAccounts` on https://api.mainnet-beta.solana.com — 200 at 2026-12-02T16:29:20Z

---

Data: [Coingecko API](https://www.coingecko.com/en/api) · onchain: Solana mainnet-beta RPC. Not investment advice.
