# Due diligence: Bonk (BONK)

*Query:* `BONK` · *resolved by:* ticker · *generated:* 2026-12-02 16:29 UTC

**Verdict: NO MAJOR RED FLAGS** — 1 flag(s), 0 high severity.

Every figure below is followed by the API call that produced it. Nothing is estimated; if a call failed the field says `n/a`.

## 1. Market snapshot

| Metric | Value |
| --- | --- |
| Price | $0.00000216 |
| Market cap | $190.35M |
| Fully diluted valuation | $190.35M |
| 24h volume | $24.62M |
| Market-cap rank | 158 |
| 24h / 7d / 30d change | -2.22% / +6.64% / -23.13% |
| Distance from ATH | -96.29% |

Source: `https://pro-api.coingecko.com/api/v3/coins/bonk?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false` — HTTP 200 at 2026-12-02T16:29:13Z

## 2. Liquidity and venues

100 trading pairs tracked by Coingecko. Volume/market-cap ratio: 12.93%.

| Venue | Pair | 24h volume | Spread |
| --- | --- | --- | --- |
| Meteora | DEZX…B263/EPJF…DT1V | $2.71M | 0.604% |
| BloFin | BONK/USDT | $2.57M | 1.376% |
| Orca | DEZX…B263/SO11…1112 | $2.06M | 0.604% |
| Binance | BONK/USDT | $1.33M | 0.461% |
| WEEX | BONK/USDT | $989.0K | 0.922% |

Source: `https://pro-api.coingecko.com/api/v3/coins/bonk?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false` — HTTP 200 at 2026-12-02T16:29:13Z

## 3. Solana onchain facts

| Field | Value |
| --- | --- |
| Mint | `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263` |
| Decimals | 5 |
| Total supply (raw) | 8799426398107631134 |
| Mint authority | **none (revoked)** |
| Freeze authority | **none (revoked)** |
| Holder addresses (Coingecko) | 1,021,328 |
| GeckoTerminal trust score | 62.0 / 100 |

Source: Solana JSON-RPC `getAccountInfo` on `https://api.mainnet-beta.solana.com` — 200 at 2026-12-02T16:29:14Z

Source: `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/info` — HTTP 200 at 2026-12-02T16:29:15Z

## 4. Holder concentration

Top 10 holders, largest first. Top-10 share of supply: **40.6%**.

| # | Address | Share | Amount | Type |
| --- | --- | --- | --- | --- |
| 1 | `51yZyD…bmQU5j` | 10.40% | 9147095173273.732 | wallet |
| 2 | `9WzDXw…YtAWWM` | 9.49% | 8346946754592.07 | wallet |
| 3 | `5Lncei…iXYzA7` | 4.84% | 4259920238962.2944 | wallet |
| 4 | `8Mm46C…zrMZQH` | 2.94% | 2589907047656.7603 | wallet |
| 5 | `3B7XAQ…hhei9z` | 2.92% | 2572325533521.4863 | wallet |
| 6 | `DDrxSA…iVhGr6` | 2.51% | 2209852038135.0923 | wallet |
| 7 | `1tjoQz…EFu7km` | 2.45% | 2155369217150.9502 | wallet |
| 8 | `AVPKzX…E3qHg5` | 2.02% | 1781757000604.9812 | wallet |
| 9 | `2Ejnns…z2Ps3e` | 1.76% | 1548586413218.0322 | wallet |
| 10 | `Am8MAE…i2B4hg` | 1.23% | 1085331789761.0654 | wallet |

Source: `https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/top_holders?page=1` — HTTP 200 at 2026-12-02T16:29:14Z

## 5. Risk flags

- **LOW — Notable holder concentration.** 40.6% of supply sits in the 10 largest non-pool accounts. *(from: largest token accounts)*

## 6. Sources

1. `search ticker` → https://pro-api.coingecko.com/api/v3/search?query=BONK — HTTP 200 at 2026-12-02T16:29:13Z
2. `coin detail` → https://pro-api.coingecko.com/api/v3/coins/bonk?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false — HTTP 200 at 2026-12-02T16:29:13Z
3. `30d price history` → https://pro-api.coingecko.com/api/v3/coins/bonk/market_chart?vs_currency=usd&days=30&interval=daily — HTTP 200 at 2026-12-02T16:29:14Z
4. `top holders (onchain)` → https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/top_holders?page=1 — HTTP 200 at 2026-12-02T16:29:14Z
5. `token info (onchain)` → https://pro-api.coingecko.com/api/v3/onchain/networks/solana/tokens/DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263/info — HTTP 200 at 2026-12-02T16:29:15Z
6. `mint account` → Solana RPC `getAccountInfo` on https://api.mainnet-beta.solana.com — 200 at 2026-12-02T16:29:14Z
7. `holder accounts` → Solana RPC `getMultipleAccounts` on https://api.mainnet-beta.solana.com — 200 at 2026-12-02T16:29:15Z

---

Data: [Coingecko API](https://www.coingecko.com/en/api) · onchain: Solana mainnet-beta RPC. Not investment advice.
