# Due diligence: Solana (SOL)

*Query:* `SOL` · *resolved by:* ticker · *generated:* 2026-12-02 16:29 UTC

**Verdict: NO MAJOR RED FLAGS** — 1 flag(s), 0 high severity.

Every figure below is followed by the API call that produced it. Nothing is estimated; if a call failed the field says `n/a`.

## 1. Market snapshot

| Metric | Value |
| --- | --- |
| Price | $72.00 |
| Market cap | $42.67B |
| Fully diluted valuation | $45.98B |
| 24h volume | $2.25B |
| Market-cap rank | 7 |
| 24h / 7d / 30d change | -1.74% / +6.42% / -22.89% |
| Distance from ATH | -75.45% |

Source: `https://pro-api.coingecko.com/api/v3/coins/solana?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false` — HTTP 200 at 2026-12-02T16:29:16Z

## 2. Liquidity and venues

100 trading pairs tracked by Coingecko. Volume/market-cap ratio: 5.27%.

| Venue | Pair | 24h volume | Spread |
| --- | --- | --- | --- |
| FameEX | SOL/USDT | $146.90M | 0.014% |
| CoinUp.io | SOL/USDT | $135.41M | 0.028% |
| Binance | SOL/USDT | $134.52M | 0.014% |
| Bitazza | SOL/THB | $129.76M | 0.141% |
| Binance | SOL/USDC | $117.95M | 0.014% |

Source: `https://pro-api.coingecko.com/api/v3/coins/solana?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false` — HTTP 200 at 2026-12-02T16:29:16Z

## 3. Solana onchain facts

No Solana mint resolved for this asset.

## 4. Holder concentration

Holder data unavailable (every holder source failed).

## 5. Risk flags

- **LOW — No Solana mint found.** Coingecko lists no Solana contract for this asset. *(from: coin detail)*

## 6. Sources

1. `search ticker` → https://pro-api.coingecko.com/api/v3/search?query=SOL — HTTP 200 at 2026-12-02T16:29:16Z
2. `coin detail` → https://pro-api.coingecko.com/api/v3/coins/solana?localization=false&tickers=true&market_data=true&community_data=false&developer_data=false&sparkline=false — HTTP 200 at 2026-12-02T16:29:16Z
3. `30d price history` → https://pro-api.coingecko.com/api/v3/coins/solana/market_chart?vs_currency=usd&days=30&interval=daily — HTTP 200 at 2026-12-02T16:29:17Z

---

Data: [Coingecko API](https://www.coingecko.com/en/api) · onchain: Solana mainnet-beta RPC. Not investment advice.
