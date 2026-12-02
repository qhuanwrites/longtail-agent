# Due diligence: USDC (USDC)

*Query:* `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` · *resolved by:* solana_mint · *generated:* 2026-12-02 07:07 UTC

**Verdict: CAUTION** — 3 flag(s), 0 high severity.

Every figure below is followed by the API call that produced it. Nothing is estimated; if a call failed the field says `n/a`.

## 1. Market snapshot

| Metric | Value |
| --- | --- |
| Price | $0.9996 |
| Market cap | $68.73B |
| Fully diluted valuation | $68.79B |
| 24h volume | $11.49B |
| Market-cap rank | 5 |
| 24h / 7d / 30d change | +0.01% / +0.01% / +0.00% |
| Distance from ATH | -4.21% |

Source: `https://pro-api.coingecko.com/api/v3/coins/usd-coin?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false` — HTTP 200 at 2026-12-02T07:07:41Z

## 2. Liquidity and venues

100 trading pairs tracked by Coingecko. Volume/market-cap ratio: 16.71%.

| Venue | Pair | 24h volume | Spread |
| --- | --- | --- | --- |
| De¹ | USDC/WBTC | $5.53B | n/a |
| Binance | USDC/USDT | $1.85B | 0.011% |
| De¹ | USDC/ETH | $833.46M | n/a |
| Deribit Spot | BTC/USDC | $620.82M | 0.010% |
| Bullish | BTC/USDC | $514.66M | 0.010% |

Source: `https://pro-api.coingecko.com/api/v3/coins/usd-coin?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false` — HTTP 200 at 2026-12-02T07:07:41Z

## 3. Solana onchain facts

| Field | Value |
| --- | --- |
| Mint | `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v` |
| Decimals | 6 |
| Total supply (raw) | 8368097636107330 |
| Mint authority | BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG |
| Freeze authority | 7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar |
| Holder addresses (Coingecko) | 9,625,456 |
| GeckoTerminal trust score | 79.2 / 100 |

Source: Solana JSON-RPC `getAccountInfo` on `https://api.mainnet-beta.solana.com` — 200 at 2026-12-02T07:07:42Z

Source: `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/info` — HTTP 200 at 2026-12-02T07:07:42Z

## 4. Holder concentration

Top 10 holders, largest first. Top-10 share of supply: **38.0%**.

| # | Address | Share | Amount |
| --- | --- | --- | --- |
| 1 | `7VHUFJ…or4BmE` | 21.87% | 1839430344.180068 |
| 2 | `H8BgJg…NX5hss` | 3.78% | 317739577.525 |
| 3 | `4Dg89g…AE3xvi` | 3.61% | 303628449.334995 |
| 4 | `DBD8hA…H8ZcFY` | 1.78% | 149993690.853 |
| 5 | `E1bQJ8…Wx2bux` | 1.78% | 149841166.128034 |
| 6 | `8Vkgsa…q8RaJD` | 1.19% | 100347742.782646 |
| 7 | `AVzP2G…NWQK49` | 1.12% | 93836168.579161 |
| 8 | `8DfHuY…cqm8hU` | 1.00% | 83829295.483753 |
| 9 | `3csuXZ…L51spj` | 0.99% | 83147769.868364 |
| 10 | `7s1da8…h4or2Z` | 0.91% | 76484097.779975 |

Source: `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/top_holders?page=1` — HTTP 200 at 2026-12-02T07:07:42Z

## 5. Risk flags

- **MEDIUM — Concentrated holder base.** 38.0% of supply sits in the 10 largest token accounts. *(from: largest token accounts)*
- **LOW — Mint authority is still live.** `BJE5MMbqXjVwjAF7oxwPYXnTXDyspzZyt4vwenNw5ruG` can mint new supply at will. Expected for a stablecoin, but it is a centralisation point. *(from: mint account)*
- **LOW — Freeze authority is still live.** `7dGbd2QZcCKcTndnHcTL8q7SMVXAkp688NTQYwrRCrar` can freeze holder accounts. Normal for a regulated issuer; it can still freeze your balance. *(from: mint account)*

## 6. Sources

1. `resolve Solana mint` → https://pro-api.coingecko.com/api/v3/coins/solana/contract/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v?localization=false&tickers=false&market_data=true&community_data=false&developer_data=false — HTTP 200 at 2026-12-02T07:07:41Z
2. `coin detail` → https://pro-api.coingecko.com/api/v3/coins/usd-coin?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false — HTTP 200 at 2026-12-02T07:07:41Z
3. `30d price history` → https://pro-api.coingecko.com/api/v3/coins/usd-coin/market_chart?vs_currency=usd&days=30&interval=daily — HTTP 200 at 2026-12-02T07:07:42Z
4. `top holders (onchain)` → https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/top_holders?page=1 — HTTP 200 at 2026-12-02T07:07:42Z
5. `token info (onchain)` → https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v/info — HTTP 200 at 2026-12-02T07:07:42Z
6. `mint account` → Solana RPC `getAccountInfo` on https://api.mainnet-beta.solana.com — 200 at 2026-12-02T07:07:42Z

---

Data: [Coingecko API](https://www.coingecko.com/en/api) · onchain: Solana mainnet-beta RPC. Not investment advice.
