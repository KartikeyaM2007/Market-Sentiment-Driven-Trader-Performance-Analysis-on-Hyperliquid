# Market Sentiment Driven Trader Performance Analysis on Hyperliquid

## Executive Summary

This analysis connects **184,263 Hyperliquid trades** with Bitcoin Fear and Greed sentiment labels over the period **2023-03-28 10:40:00 to 2025-02-19 21:20:00**. The merged dataset produced a total closed PnL of **$10.23M**.

The strongest overall regime was **Fear**, contributing **$6.70M** or **65.52%** of total PnL. However, the highest average PnL per trade came from **Greed** at **$87.89** per trade, and the highest win rate came from **Extreme Greed** at **49.01%**. This means sentiment is useful as a **risk and allocation filter**, but it should not be treated as a direct trading signal by itself.

## Objective

The objective is to explore the relationship between market sentiment and trader performance, then identify patterns that can support smarter trading decisions around position sizing, side selection, risk control, and symbol selection.

## Datasets Used

1. **Historical Hyperliquid Trader Data**
   Contains account, symbol, execution price, trade size, side, timestamp, position direction, closed PnL, fees, and transaction level metadata.

2. **Bitcoin Fear and Greed Index**
   Contains date level sentiment classification used to label each trading record with the broader market regime.

## Methodology

1. Loaded both datasets and standardized date fields.
2. Converted PnL, price, size, and fee columns into numeric values.
3. Merged each trade with the sentiment label for the same calendar date.
4. Built sentiment level, side level, symbol level, account level, and weekday level aggregations.
5. Evaluated total PnL, average PnL, median PnL, win rate, volatility, maximum profit, maximum loss, and volume adjusted PnL.
6. Interpreted charts to separate broad regime effects from outlier driven performance.

## Dataset Overview

| Metric | Value |
|---|---:|
| Total merged trades | 184,263 |
| Date range | 2023-03-28 10:40:00 to 2025-02-19 21:20:00 |
| Total closed PnL | $10.23M |
| Sentiment classes | Fear, Greed, Extreme Greed, Neutral |
| Best total PnL regime | Fear |
| Highest win rate regime | Extreme Greed |
| Largest single loss regime | Greed |

## Sentiment Level Performance

| Sentiment     | Trades   | Trade Share   | Total PnL   | PnL Share   | Avg PnL   | Win Rate   | PnL Std   | Max Profit   | Max Loss   |   Max Profit / Max Loss |
|:--------------|:---------|:--------------|:------------|:------------|:----------|:-----------|:----------|:-------------|:-----------|------------------------:|
| Fear          | 133,871  | 72.65%        | $6.70M      | 65.52%      | $50.05    | 41.51%     | $909.12   | $135.33K     | -$35.68K   |                    3.79 |
| Greed         | 36,289   | 19.69%        | $3.19M      | 31.19%      | $87.89    | 44.65%     | $1.15K    | $44.22K      | -$117.99K  |                    0.37 |
| Extreme Greed | 6,962    | 3.78%         | $176.97K    | 1.73%       | $25.42    | 49.01%     | $306.17   | $2.50K       | -$21.52K   |                    0.12 |
| Neutral       | 7,141    | 3.88%         | $158.74K    | 1.55%       | $22.23    | 31.72%     | $633.70   | $18.28K      | -$18.36K   |                    1    |

### Sentiment Level Interpretation

- **Fear** generated the largest total PnL at **$6.70M**, mainly because it also had the highest trade concentration with **72.65%** of all trades.
- **Greed** had the best average PnL per trade at **$87.89**, but it also had the largest single trade loss of **-$117.99K** and the highest PnL volatility.
- **Extreme Greed** had the highest win rate at **49.01%**, but total PnL remained small because the trade count was much lower.
- **Neutral** was the weakest regime by win rate at **31.72%**, which suggests neutral conditions may have provided less directional edge in this sample.

## Risk and Volume Adjusted View

The original output table had `avg_pnl_per_size` as missing, so this report recomputes a volume adjusted metric using `Size_USD` from the merged trade data.

| Sentiment     | Trades   | Volume USD   | Avg Trade Size   | Total Fees   | PnL per $1K Volume   | Median PnL per $1K Trade   |
|:--------------|:---------|:-------------|:-----------------|:-------------|:---------------------|:---------------------------|
| Fear          | 133,871  | $704.16M     | $5.26K           | $145.02K     | $9.51                | $0.00                      |
| Greed         | 36,289   | $115.50M     | $3.18K           | $24.33K      | $27.61               | $0.00                      |
| Extreme Greed | 6,962    | $39.41M      | $5.66K           | $6.81K       | $4.49                | $0.00                      |
| Neutral       | 7,141    | $21.84M      | $3.06K           | $8.74K       | $7.27                | $0.00                      |

### Risk Interpretation

- **Greed** produced the highest PnL per $1,000 traded volume, suggesting stronger capital efficiency during Greed periods.
- **Fear** produced the best absolute PnL, but because it had a much larger number of trades, part of its dominance is explained by activity concentration.
- The median PnL per $1,000 trade is zero across regimes, which indicates that the distribution is heavily affected by many flat or near zero PnL records and a smaller number of large winning or losing trades.
- Greed needs stricter risk control because it combines high average PnL with the largest observed drawdown event.

## Side and Sentiment Analysis

| Side   | Sentiment     | Trades   | Total PnL   | Avg PnL   | Win Rate   |
|:-------|:--------------|:---------|:------------|:----------|:-----------|
| BUY    | Fear          | 66,081   | $3.84M      | $58.07    | 26.10%     |
| SELL   | Greed         | 20,868   | $3.00M      | $143.62   | 61.33%     |
| SELL   | Fear          | 67,790   | $2.86M      | $42.22    | 56.54%     |
| BUY    | Greed         | 15,421   | $192.60K    | $12.49    | 22.07%     |
| SELL   | Neutral       | 3,636    | $103.90K    | $28.58    | 24.64%     |
| SELL   | Extreme Greed | 3,591    | $90.74K     | $25.27    | 52.13%     |
| BUY    | Extreme Greed | 3,371    | $86.23K     | $25.58    | 45.68%     |
| BUY    | Neutral       | 3,505    | $54.84K     | $15.65    | 39.06%     |

### Side Based Interpretation

- The best total side sentiment combination was **BUY during Fear**, producing **$3.84M**.
- The best average PnL combination with meaningful sample size was **SELL during Greed**, with average PnL of **$143.62** and win rate of **61.33%**.
- In Greed conditions, SELL trades strongly outperformed BUY trades by total PnL and win rate, suggesting that fading overheated sentiment may have worked better than following momentum in this dataset.
- In Fear conditions, BUY trades produced the highest absolute PnL, but SELL trades had a much higher win rate. This implies that Fear created large upside opportunities, but with lower hit rate.

## Top Symbol Sentiment Combinations

| Symbol   | Sentiment   | Trades   | Total PnL   | Avg PnL   | Win Rate   |
|:---------|:------------|:---------|:------------|:----------|:-----------|
| @107     | Greed       | 13,687   | $2.59M      | $189.04   | 56.18%     |
| HYPE     | Fear        | 57,236   | $1.84M      | $32.06    | 42.02%     |
| ETH      | Fear        | 5,372    | $1.45M      | $269.04   | 46.39%     |
| SOL      | Fear        | 7,004    | $1.37M      | $195.97   | 41.23%     |
| BTC      | Fear        | 16,168   | $552.11K    | $34.15    | 35.66%     |
| MELANIA  | Fear        | 3,322    | $316.80K    | $95.36    | 33.59%     |
| ENA      | Fear        | 651      | $204.46K    | $314.07   | 33.64%     |
| @107     | Fear        | 13,698   | $189.52K    | $13.84    | 39.52%     |
| ZRO      | Neutral     | 1,146    | $143.81K    | $125.49   | 33.25%     |
| SUI      | Fear        | 1,142    | $127.96K    | $112.05   | 44.31%     |

### Symbol Level Interpretation

- The strongest symbol sentiment pair was **@107 during Greed**, generating **$2.59M** across **13,687** trades.
- HYPE, ETH, SOL, and BTC were major contributors during Fear, indicating that high activity and large cap assets carried much of the regime level PnL.
- Symbol performance changes by sentiment, so the strategy should not rank symbols only by global historical PnL.

## Top Symbols Overall

| Symbol   | Trades   | Total PnL   | Avg PnL   | Win Rate   |
|:---------|:---------|:------------|:----------|:-----------|
| @107     | 27,385   | $2.78M      | $101.40   | 47.85%     |
| HYPE     | 62,446   | $1.91M      | $30.61    | 41.74%     |
| ETH      | 10,862   | $1.43M      | $131.75   | 36.39%     |
| SOL      | 8,523    | $1.37M      | $160.87   | 39.41%     |
| BTC      | 20,135   | $659.31K    | $32.74    | 34.83%     |
| MELANIA  | 3,322    | $316.80K    | $95.36    | 33.59%     |
| ENA      | 990      | $217.33K    | $219.52   | 31.31%     |
| SUI      | 1,847    | $198.68K    | $107.57   | 44.07%     |
| ZRO      | 1,239    | $183.78K    | $148.33   | 36.72%     |
| DOGE     | 826      | $147.54K    | $178.62   | 48.67%     |

## Account Level Performance

| Account             | Sentiment   | Trades   | Total PnL   | Avg PnL   | Win Rate   |
|:--------------------|:------------|:---------|:------------|:----------|:-----------|
| 0x083384f8...2a9012 | Fear        | 3,356    | $1.93M      | $574.41   | 40.55%     |
| 0xb1231a4a...bfed23 | Greed       | 2,311    | $1.42M      | $615.28   | 43.53%     |
| 0xbaaaf657...637864 | Fear        | 21,190   | $940.16K    | $44.37    | 46.75%     |
| 0xbee1707d...437aab | Greed       | 9,883    | $684.22K    | $69.23    | 56.93%     |
| 0x4acb90e7...ffb9f4 | Fear        | 3,806    | $613.33K    | $161.15   | 49.53%     |
| 0xb1231a4a...bfed23 | Fear        | 7,380    | $553.82K    | $75.04    | 39.11%     |
| 0x513b8629...9c4ff1 | Fear        | 5,777    | $403.50K    | $69.85    | 41.56%     |
| 0x72c6a462...f892a0 | Fear        | 939      | $341.95K    | $364.16   | 39.62%     |
| 0x72743ae2...b2afbd | Greed       | 202      | $327.55K    | $1.62K    | 51.49%     |
| 0xbd5fead7...ddb5c3 | Fear        | 2,211    | $325.44K    | $147.19   | 37.22%     |

### Account Level Interpretation

The top performing accounts were not evenly distributed across sentiment regimes. Several accounts generated most of their profit in Fear or Greed conditions, which suggests that trader skill or strategy style may be regime dependent. These accounts should be studied separately for sizing behavior, symbol preference, and side bias before using them as signals.

## Weekday and Sentiment Analysis

| Weekday   | Sentiment     | Trades   | Total PnL   | Avg PnL   | Win Rate   |
|:----------|:--------------|:---------|:------------|:----------|:-----------|
| Wednesday | Fear          | 133,871  | $6.70M      | $50.05    | 41.51%     |
| Sunday    | Greed         | 35,241   | $3.19M      | $90.50    | 45.16%     |
| Saturday  | Extreme Greed | 6,962    | $176.97K    | $25.42    | 49.01%     |
| Wednesday | Neutral       | 7,141    | $158.74K    | $22.23    | 31.72%     |
| Tuesday   | Greed         | 1,048    | $155.50     | $0.15     | 27.39%     |

The weekday table is highly concentrated because the merged sentiment periods in the dataset fall into a small number of weekday and sentiment combinations. This should be treated as descriptive rather than causal.

## Chart Based Observations

### 1. Total PnL by Sentiment

The total PnL chart shows Fear as the largest contributor, followed by Greed. Extreme Greed and Neutral contributed much less to total PnL.

### 2. Win Rate by Sentiment

Extreme Greed had the highest win rate, but this did not translate into the highest total PnL. This shows why win rate alone is not enough for strategy design.

### 3. PnL Distribution by Sentiment

The PnL distribution is strongly outlier driven. Fear has the largest positive outlier, while Greed has the largest negative outlier. The median remains close to zero across all sentiments.

### 4. Side Sentiment Heatmap

The heatmap shows that SELL trades during Greed and BUY trades during Fear were the most important combinations. This supports a regime aware side bias rather than one fixed long or short rule.

### 5. Top Symbols by Total PnL

The top symbol chart shows that `@107`, HYPE, ETH, SOL, and BTC generated most of the symbol level profit. The portfolio should therefore monitor whether performance is broadly distributed or dependent on a small number of symbols.

### 6. Cumulative PnL Over Time

The cumulative PnL curve rises in large steps instead of a smooth line. This means performance is concentrated around specific periods or outlier trades, so robustness testing is required before turning this into an automated strategy.

## Strategy Recommendations

1. **Use sentiment as a risk filter, not as a standalone signal.**  
   Sentiment alone does not decide direction. It works better when combined with side, symbol, account quality, and trade size.

2. **Apply stricter drawdown control during Greed.**  
   Greed had the highest average PnL but also the largest single loss and highest volatility. Position sizing should be reduced or capped when Greed signals are active.

3. **Favor regime specific side bias.**  
   In this dataset, BUY during Fear generated the highest total PnL, while SELL during Greed showed strong average PnL and win rate.

4. **Rank symbols separately by sentiment.**  
   The best symbol during Greed was not the same as the best set of symbols during Fear. Symbol selection should be sentiment conditioned.

5. **Track high performing accounts by regime.**  
   Some accounts appear highly profitable only under specific sentiment conditions. Their trades should be segmented before copying or weighting.

6. **Do outlier and robustness checks before deployment.**  
   Since cumulative PnL is step like and distributions contain large outliers, the strategy should be tested with outlier removal, rolling windows, and walk forward validation.

## Limitations

- The current analysis is observational and does not prove causality.
- The dataset appears to have many zero or near zero PnL rows, which affects median PnL and win rate interpretation.
- The original `avg_pnl_per_size` field was missing in the generated output, so volume adjusted metrics were recomputed using `Size_USD`.
- Sentiment is daily, while trades are intraday. Intraday regime shifts are not captured.
- Account level results may be affected by survivorship, capital differences, and uneven trade frequency.

## Final Conclusion

Market sentiment has a measurable relationship with Hyperliquid trader performance. **Fear** was the strongest total PnL regime, while **Greed** was more efficient on an average and volume adjusted basis but carried the highest downside risk. The most practical strategy is a sentiment aware framework that adjusts leverage, side bias, symbol selection, and account weighting according to the active market regime.
