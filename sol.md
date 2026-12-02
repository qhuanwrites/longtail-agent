# Due diligence: Solana (SOL)

*Query:* `SOL` · *resolved by:* ticker · *generated:* 2026-12-02 07:07 UTC

**Verdict: NO MAJOR RED FLAGS** — 1 flag(s), 0 high severity.

Every figure below is followed by the API call that produced it. Nothing is estimated; if a call failed the field says `n/a`.

## 1. Market snapshot

| Metric | Value |
| --- | --- |
| Price | $72.36 |
| Market cap | $42.88B |
| Fully diluted valuation | $46.20B |
| 24h volume | $2.14B |
| Market-cap rank | 7 |
| 24h / 7d / 30d change | -0.84% / +5.22% / -23.32% |
| Distance from ATH | -75.33% |

Source: `https://pro-api.coingecko.com/api/v3/coins/solana?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false` — HTTP 200 at 2026-12-02T07:07:40Z

## 2. Liquidity and venues

100 trading pairs tracked by Coingecko. Volume/market-cap ratio: 4.99%.

| Venue | Pair | 24h volume | Spread |
| --- | --- | --- | --- |
| FameEX | SOL/USDT | $177.81M | 0.014% |
| CoinUp.io | SOL/USDT | $139.94M | 0.028% |
| Binance | SOL/USDT | $132.59M | 0.014% |
| Bitazza | SOL/THB | $128.18M | 0.142% |
| Deepcoin | SOL/USDT | $106.46M | 0.014% |

Source: `https://pro-api.coingecko.com/api/v3/coins/solana?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false` — HTTP 200 at 2026-12-02T07:07:40Z

## 3. Solana onchain facts

No Solana mint resolved for this asset.

## 4. Holder concentration

Holder data unavailable (every holder source failed).

## 5. Risk flags

- **LOW — No Solana mint found.** Coingecko lists no Solana contract for this asset. *(from: coin detail)*

## 6. Sources

1. `search ticker` → https://pro-api.coingecko.com/api/v3/search?query=SOL — HTTP 200 at 2026-12-02T07:07:40Z
2. `coin detail` → https://pro-api.coingecko.com/api/v3/coins/solana?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false — HTTP 200 at 2026-12-02T07:07:40Z
3. `30d price history` → https://pro-api.coingecko.com/api/v3/coins/solana/market_chart?vs_currency=usd&days=30&interval=daily — HTTP 200 at 2026-12-02T07:07:40Z

---

Data: [Coingecko API](https://www.coingecko.com/en/api) · onchain: Solana mainnet-beta RPC. Not investment advice.
