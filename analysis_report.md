# Trader Performance vs Market Sentiment (Hyperliquid)

## Data Overview
- Historical trader data: 211,224 trades (16 columns), parsed from `historical_data.csv`, date range 2023-05-01 to 2025-05-01 (IST timestamps).
- Sentiment data: Fear & Greed Index daily values, joined by date from `fear_greed_index.csv`.
- Missing sentiment labels after join: 6 trades (<0.003%).

## Approach
1. Parsed `Timestamp IST` to daily buckets and merged with daily sentiment.
2. Computed trade-level performance metrics (Closed PnL, win rate, size, fee).
3. Aggregated by sentiment classification, trade side, and crossed status.
4. Measured daily correlations between sentiment value and trading outcomes.
5. Computed per-trader risk metrics (profit factor, Sharpe, max drawdown, ROI, frequency).
6. Ranked traders within each sentiment regime and flagged contrarian/consistent performers.

## Key Results
### Overall performance
- Total PnL: 10,296,958.94
- Avg PnL per trade: 48.75 (median 0.00)
- Win rate: 41.1%
- Avg trade size: 5,639 USD; avg fee: 1.164 USD

### Performance by sentiment classification
| Sentiment | Trades | Total PnL | Avg PnL | Win Rate | Avg Size (USD) | Avg Fee |
| --- | --- | --- | --- | --- | --- | --- |
| Fear | 61,837 | 3,357,155 | 54.29 | 42.1% | 7,816 | 1.495 |
| Greed | 50,303 | 2,150,129 | 42.74 | 38.5% | 5,737 | 1.254 |
| Extreme Greed | 39,992 | 2,715,171 | 67.89 | 46.5% | 3,112 | 0.676 |
| Neutral | 37,686 | 1,292,921 | 34.31 | 39.7% | 4,783 | 1.045 |
| Extreme Fear | 21,400 | 739,110 | 34.54 | 37.1% | 5,350 | 1.116 |

**Interpretation:** Extreme Greed has the highest avg PnL and win rate, despite the smallest average trade size. Fear has the largest trade sizes and highest activity, but not the strongest win rate.

### Risk and activity metrics by sentiment
| Sentiment | Profit Factor | Sharpe | ROI | Max Drawdown | Trades/Day |
| --- | --- | --- | --- | --- | --- |
| Fear | 6.66 | 14.43 | 0.0069 | 135,685.67 | 679.5 |
| Greed | 3.03 | 8.59 | 0.0075 | 502,730.24 | 260.6 |
| Extreme Greed | 11.02 | 17.71 | 0.0218 | 144,404.63 | 350.8 |
| Neutral | 4.32 | 12.88 | 0.0072 | 113,602.09 | 562.5 |
| Extreme Fear | 2.16 | 4.45 | 0.0065 | 145,634.38 | 1528.6 |

**Interpretation:** Extreme Greed shows the strongest risk-adjusted profile (highest profit factor and Sharpe), while Extreme Fear has the weakest Sharpe despite the highest trade intensity.

### Sentiment vs activity and outcomes (daily)
- Corr(sentiment value, total daily PnL) = -0.083 (weak negative)
- Corr(sentiment value, daily win rate) = 0.152 (weak positive)
- Corr(sentiment value, avg daily PnL) = 0.037 (very weak)
- Corr(sentiment value, daily trade count) = -0.245
- Corr(sentiment value, daily total size) = -0.264

**Interpretation:** Sentiment is not a strong predictor of daily PnL. Higher sentiment coincides with slightly higher win rates but fewer trades and smaller aggregate size.

### Trade side (BUY vs SELL)
| Side | Trades | Total PnL | Avg PnL | Win Rate |
| --- | --- | --- | --- | --- |
| BUY | 102,696 | 3,707,811 | 36.10 | 27.4% |
| SELL | 108,528 | 6,589,148 | 60.71 | 54.1% |

**Interpretation:** SELL trades outperform BUY trades across all sentiment regimes, with a materially higher win rate and average PnL. This likely reflects close-out trades or short-biased execution.

### Crossed (taker) vs non-crossed (maker)
| Crossed | Trades | Avg PnL | Win Rate | Avg Fee |
| --- | --- | --- | --- | --- |
| False | 82,821 | 69.09 | 42.1% | 0.215 |
| True | 128,403 | 35.63 | 40.5% | 1.776 |

**Interpretation:** Maker-style trades (Crossed=False) have roughly 2x the avg PnL with far lower fees.

### Coin-level sentiment sensitivity (top 5 by trade count)
| Coin | Extreme Fear Avg PnL | Extreme Greed Avg PnL | Delta |
| --- | --- | --- | --- |
| HYPE | 46.90 | 28.10 | -18.81 |
| @107 | -89.59 | 191.16 | 280.75 |
| BTC | 1.73 | 41.41 | 39.68 |
| ETH | 196.93 | -20.76 | -217.69 |
| SOL | 56.01 | 19.72 | -36.29 |

**Interpretation:** @107 benefits strongly from Extreme Greed, while ETH shows the opposite behavior (strong in Extreme Fear, negative in Extreme Greed).

### Trader rankings by sentiment (min 30 trades)
Top 3 accounts by Sharpe per regime:

| Sentiment | Account | Sharpe | Trades |
| --- | --- | --- | --- |
| Extreme Fear | 0x2c229d22b100a7beb69122eed721cee9b24011dd | 7.38 | 112 |
| Extreme Fear | 0xbee1707d6b44d4d52bfe19e41f8a828645437aab | 6.60 | 5,079 |
| Extreme Fear | 0xb1231a4a2dd02f2276fa3c5e2a2f3436e6bfed23 | 6.52 | 739 |
| Fear | 0xbaaaf6571ab7d571043ff1e313a9609a10637864 | 14.51 | 12,437 |
| Fear | 0x75f7eeb85dc639d5e99c78f95393aa9a5f1170d4 | 10.97 | 1,664 |
| Fear | 0x8477e447846c758f5a675856001ea72298fd9cb5 | 10.10 | 1,474 |
| Neutral | 0x513b8629fe877bb581bf244e326a047b249c4ff1 | 11.21 | 2,517 |
| Neutral | 0xbaaaf6571ab7d571043ff1e313a9609a10637864 | 8.00 | 4,270 |
| Neutral | 0x2c229d22b100a7beb69122eed721cee9b24011dd | 6.73 | 1,015 |
| Greed | 0xa0feb3725a9335f49874d7cd8eaad6be45b27416 | 17.28 | 4,115 |
| Greed | 0x75f7eeb85dc639d5e99c78f95393aa9a5f1170d4 | 14.84 | 2,618 |
| Greed | 0x28736f43f1e871e6aa8b1148d38d4994275d72c4 | 11.18 | 2,970 |
| Extreme Greed | 0x75f7eeb85dc639d5e99c78f95393aa9a5f1170d4 | 19.17 | 3,831 |
| Extreme Greed | 0xa0feb3725a9335f49874d7cd8eaad6be45b27416 | 15.99 | 3,497 |
| Extreme Greed | 0x28736f43f1e871e6aa8b1148d38d4994275d72c4 | 13.20 | 7,481 |

Full ranked lists (top 10 by total PnL, Sharpe, profit factor, ROI, and win rate) are in `analysis_trader_rankings.csv`.

### Contrarian vs momentum strength
Contrarian score = Avg PnL (Extreme Fear) - Avg PnL (Extreme Greed), min 30 trades in both regimes.

| Type | Account | Extreme Fear Avg PnL | Extreme Greed Avg PnL | Score |
| --- | --- | --- | --- | --- |
| Contrarian | 0x083384f897ee0f19899168e3b1bec365f52a9012 | 1,247.69 | -42.63 | 1,290.32 |
| Contrarian | 0x72c6a4624e1dffa724e6d00d64ceae698af892a0 | 900.00 | 2.53 | 897.48 |
| Contrarian | 0x8170715b3b381dffb7062c0298972d4727a0a63b | 79.96 | -195.26 | 275.22 |
| Contrarian | 0x4f93fead39b70a1824f981a54d4e55b278e9f760 | 200.40 | 52.83 | 147.57 |
| Contrarian | 0x420ab45e0bd8863569a5efbb9c05d91f40624641 | 155.10 | 37.22 | 117.88 |
| Momentum | 0x39cef799f8b69da1995852eea189df24eb5cae3c | -45.67 | 125.27 | -170.94 |
| Momentum | 0x513b8629fe877bb581bf244e326a047b249c4ff1 | -205.55 | 0.00 | -205.55 |
| Momentum | 0x3998f134d6aaa2b6a5f723806d00fd2bbbbce891 | -216.61 | 192.50 | -409.11 |
| Momentum | 0x6d6a4b953f202f8df5bed40692e7fd865318264a | 14.25 | 428.02 | -413.78 |
| Momentum | 0xb1231a4a2dd02f2276fa3c5e2a2f3436e6bfed23 | 12.92 | 672.74 | -659.82 |

### Consistent performers across regimes
Accounts with multiple positive regimes (avg PnL > 0 and win rate >= 50%, min 30 trades per regime):

| Account | Positive Regimes | Regimes Covered | Avg PnL | Total PnL | Trades |
| --- | --- | --- | --- | --- | --- |
| 0x75f7eeb85dc639d5e99c78f95393aa9a5f1170d4 | 4 | 5 | 40.16 | 379,095.41 | 9,893 |
| 0x2c229d22b100a7beb69122eed721cee9b24011dd | 3 | 5 | 58.98 | 168,658.00 | 3,239 |
| 0x083384f897ee0f19899168e3b1bec365f52a9012 | 2 | 5 | 522.36 | 1,600,229.82 | 3,818 |
| 0x430f09841d65beb3f27765503d0f850b8bce7713 | 2 | 4 | 189.66 | 292,256.92 | 1,222 |
| 0x4acb90e786d897ecffb614dc822eb231b4ffb9f4 | 2 | 5 | 146.85 | 677,747.05 | 4,356 |


## Suggested Strategy Ideas
- **Sentiment-aware sizing:** Scale down in Fear and scale up in Extreme Greed for coins that benefit from high sentiment (e.g., @107, BTC).
- **Maker-first execution:** Favor non-crossed orders, especially in Fear/Greed regimes where the fee drag is most pronounced.
- **Coin-specific playbooks:** Avoid blanket sentiment rules; ETH behaves differently from @107 and BTC under extreme sentiment.
- **Trader segmentation:** Identify accounts with strong sentiment sensitivity and tailor risk limits or strategy guidance per cohort.

## Limitations and Assumptions
- PnL and size values are treated as USD-denominated as provided in the dataset.
- Sentiment is daily; intraday shifts are not captured in the join.
- Sharpe is computed on per-trade PnL (mean/std * sqrt(trades)), not on time-normalized returns.
- Max drawdown is computed from cumulative trade PnL order, not portfolio equity.
- ROI uses total PnL divided by total trade size (proxy, not capital-at-risk).
- Rankings use a minimum 30 trades per regime; profit factor can be unstable when losses are sparse.
- Trend-type analysis (bull/bear) is not included due to missing price series in the provided data.
- Results are descriptive correlations, not causal effects.
- Some accounts and coins have low sample sizes in extremes; deltas should be read with caution.

## Charts
![Avg PnL and Win Rate by Sentiment](chart_sentiment_performance.png)
![Sentiment Delta by Coin (Top 5 by Trades)](chart_coin_sentiment_delta.png)

## Reproducibility
Run the analysis and regenerate outputs:
```
python analysis.py
```

## Outputs
Generated analysis artifacts for reproducibility:
- `analysis.py`
- `analysis_classification_summary.csv`
- `analysis_side_summary.csv`
- `analysis_crossed_summary.csv`
- `analysis_daily_summary.csv`
- `analysis_coin_summary_top.csv`
- `analysis_top_sensitive_accounts.csv`
- `analysis_summary.txt`
- `chart_sentiment_performance.png`
- `chart_coin_sentiment_delta.png`
- `analysis_trader_metrics_by_sentiment.csv`
- `analysis_trader_rankings.csv`
- `analysis_trader_contrarian_scores.csv`
- `analysis_trader_consistency.csv`
