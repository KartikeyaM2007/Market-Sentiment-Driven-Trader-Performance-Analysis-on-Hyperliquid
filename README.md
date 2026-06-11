# Market Sentiment Driven Trader Performance Analysis on Hyperliquid

This project explores how trader performance on Hyperliquid changes across Bitcoin market sentiment regimes such as **Fear**, **Greed**, **Extreme Greed**, and **Neutral**.

The assignment looked simple at first: merge trader data with Fear Greed data and find patterns. But the useful part is not just plotting a few charts. The real goal is to understand whether sentiment can be used as a practical risk filter for trading decisions.

So I treated this as an exploratory data analysis project, not as a forced machine learning project.

---

## Main Question

**Do traders perform differently when the Bitcoin market is fearful compared to when it is greedy?**

To answer that, I analyzed:

- total closed PnL by sentiment
- average closed PnL by sentiment
- win rate by sentiment
- max profit and max loss by sentiment
- BUY vs SELL behavior across sentiment
- symbol level performance across sentiment
- account level performance across sentiment
- cumulative PnL movement over time

---

## Dataset Used

Two datasets were used:

1. **Historical Trader Data from Hyperliquid**
   - trade account
   - symbol
   - side
   - execution price
   - size
   - leverage
   - closedPnL
   - timestamp
   - position information

2. **Bitcoin Fear Greed Index Data**
   - date
   - sentiment classification

The final merged dataset contains **184,263 trades** from **2023-03-28** to **2025-02-19**.

---

## Results Snapshot

| Metric | Result |
|---|---:|
| Total merged trades | 184,263 |
| Best sentiment by total PnL | Fear |
| Total PnL during Fear | 6,699,925.19 |
| Highest win rate sentiment | Extreme Greed |
| Extreme Greed win rate | 49.01% |
| Largest single trade loss | Greed, -117,990.10 |
| Best side sentiment pair | BUY during Fear |
| Best symbol sentiment pair | @107 during Greed |

The biggest takeaway is that **Fear generated the highest total PnL**, but **Extreme Greed had the highest win rate**. That difference matters because high win rate does not always mean best profitability.

---

## Screenshots and Output Charts

### Total PnL by Market Sentiment

![Total PnL by Market Sentiment](outputs/total_pnl_by_sentiment.png)

This chart shows that Fear contributed the largest total closed PnL. This does not automatically mean Fear is always better to trade in, because Fear also had the highest number of trades.

### Win Rate by Market Sentiment

![Win Rate by Market Sentiment](outputs/win_rate_by_sentiment.png)

Extreme Greed had the highest win rate, even though it did not generate the highest total PnL. This is why I included both win rate and PnL instead of relying on only one metric.

### Closed PnL Distribution by Sentiment

![Closed PnL Distribution by Sentiment](outputs/pnl_distribution_by_sentiment.png)

This distribution makes the risk side visible. Averages alone can hide large outlier losses and wins, so this plot helps check whether a sentiment class has extreme trades.

### Average PnL by Side and Sentiment

![Average PnL by Side and Sentiment](outputs/side_sentiment_avg_pnl_heatmap.png)

This heatmap helps answer whether BUY or SELL trades worked better under different sentiment regimes. The most interesting pattern was that SELL during Greed had strong average PnL, while BUY during Fear had the highest total PnL.

### Top Symbols by Total PnL

![Top Symbols by Total PnL](outputs/top_symbols_total_pnl.png)

This chart shows which symbols contributed the most to total profitability. It helps move the analysis from general sentiment to actual tradable assets.

### Cumulative Closed PnL Over Time

![Cumulative Closed PnL Over Time](outputs/cumulative_pnl_over_time.png)

This chart is useful as a sanity check. If most PnL comes from a few jumps, the strategy insight should be interpreted carefully instead of assuming smooth performance.

---

## Project Structure

The clean submission structure should look like this:

```text
AI_INTERN_TASK/
├── data/
│   ├── historical_trader_data.csv
│   └── fear_greed_index.csv
│
├── outputs/
│   ├── account_sentiment_performance.csv
│   ├── merged_clean_trader_sentiment_data.csv
│   ├── sentiment_performance.csv
│   ├── side_sentiment_performance.csv
│   ├── symbol_sentiment_performance.csv
│   ├── weekday_sentiment_performance.csv
│   ├── summary_report.md
│   ├── total_pnl_by_sentiment.png
│   ├── win_rate_by_sentiment.png
│   ├── pnl_distribution_by_sentiment.png
│   ├── side_sentiment_avg_pnl_heatmap.png
│   ├── top_symbols_total_pnl.png
│   └── cumulative_pnl_over_time.png
│
├── src/
│   └── run_analysis.py
│
├── analysis.ipynb
├── README.md
├── requirements.txt
└── summary_report.md
```

A candid note: my local workspace had some extra folders from other work, like virtual environments, cache folders, and an unrelated project folder. Those are not part of this assignment and should not be submitted. The final zip should contain only the files shown above.

---

## Why I Used These Tools

### Python

Python was the obvious choice because the task is mostly data cleaning, grouping, aggregation, and visualization. It is fast enough for this dataset and easy for reviewers to run locally.

### Pandas

I used Pandas because the dataset is tabular and fits comfortably in memory. There was no need to overcomplicate this with Spark or a database. Pandas also makes group level analysis very readable, which matters in a hiring assignment because the reviewer should understand the logic quickly.

### NumPy

NumPy was used for safe numeric handling, especially while creating derived metrics and avoiding divide by zero issues.

### Matplotlib

I used Matplotlib for charts because it is stable, lightweight, and works everywhere. I avoided making the visuals too fancy because the goal was to communicate the analysis clearly, not hide weak insights behind design.

### Jupyter Notebook

The notebook is included because reviewers can follow the analysis step by step. It is useful for exploration and makes the thought process easier to inspect.

### Python Script

The script version is included because notebooks alone can be messy. A script makes the project reproducible. Anyone can run one command and regenerate the outputs.

### Markdown Report

Markdown was used for the final report because it is simple, GitHub friendly, and easy to convert to PDF if required.

---

## Why I Did Not Use Machine Learning Here

I intentionally did not add a random model just to make the project look advanced.

This assignment asks for the relationship between sentiment and trader performance. That is mainly an EDA and insight extraction problem. A model would only make sense after we define a real prediction target, such as predicting next day profitability or classifying high risk trades.

Adding ML too early would create two problems:

1. It could distract from the actual business question.
2. It could easily introduce leakage if the target and time split are not handled properly.

So the honest approach was to first build clean analysis, understand the patterns, and only then decide whether prediction is worth doing.

---

## Methodology

### 1. Loaded both datasets

The trader data and Fear Greed data were loaded as CSV files.

### 2. Cleaned timestamps

The trader timestamp was converted into a proper datetime format. The sentiment date was also converted into a date field so both datasets could be merged cleanly.

### 3. Merged by date

Each trade was matched with the Bitcoin sentiment classification for the same date.

This is simple and explainable. For a stricter live trading system, I would test a one day shifted sentiment feature too, because depending on when the sentiment index is published, same day sentiment can sometimes create timing assumptions.

### 4. Converted numeric columns

Fields like closedPnL, size, leverage, and execution price were converted into numeric values. Bad values were safely coerced instead of crashing the pipeline.

### 5. Built performance tables

The analysis created grouped summaries by:

- sentiment
- account and sentiment
- symbol and sentiment
- side and sentiment
- weekday and sentiment

### 6. Created visual outputs

Charts were generated and saved in the `outputs/` folder so the final report and README can reference them directly.

---

## Key Findings

### 1. Fear had the highest total PnL

Fear generated **6,699,925.19** in total closed PnL across **133,871 trades**.

This is the strongest headline result, but it needs context. Fear also had the largest number of trades, so it is not fair to say Fear is automatically the best regime without checking average PnL, win rate, and risk.

### 2. Greed had the highest average PnL

Greed had an average PnL of **87.89**, higher than Fear, Extreme Greed, and Neutral.

This suggests that Greed had fewer trades than Fear but stronger average profitability per trade.

### 3. Extreme Greed had the highest win rate

Extreme Greed had the highest win rate at **49.01%**.

That sounds good, but total PnL was much smaller than Fear and Greed. This is a good reminder that win rate alone is not enough. Trade size and payoff distribution matter.

### 4. Greed had the largest single trade loss

The largest single trade loss was **-117,990.10** during Greed.

That makes Greed interesting but risky. It had strong average PnL, but also the worst downside outlier.

### 5. BUY during Fear was the best side sentiment pair by total PnL

BUY during Fear generated **3,837,629.65** in total PnL.

This may indicate that some traders performed well by buying into fearful conditions, but this should be treated as a historical pattern, not a blind strategy rule.

### 6. @107 during Greed was the strongest symbol sentiment pair

The strongest symbol sentiment combination was **@107 during Greed**, with total PnL of **2,587,376.56**.

Symbol level analysis matters because sentiment alone is too broad. The same market regime can produce very different results depending on the asset traded.

---

## Things I Was Careful About

### I did not overclaim causality

This analysis shows relationship, not proof that sentiment caused profitability.

### I did not hide outliers

The distribution and cumulative PnL charts are included because the dataset contains large outlier trades. Those outliers are part of the story.

### I did not rely only on win rate

Win rate can look attractive but still be misleading if losses are much larger than wins.

### I did not force unreliable metrics

The `avg_pnl_per_size` field came out as unavailable in the aggregated output after cleaning. I kept the column for transparency but did not base conclusions on it. I would rather show a limitation clearly than manufacture a fake risk adjusted number.

---

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the full analysis:

```bash
python src/run_analysis.py
```

Or open the notebook:

```bash
jupyter notebook analysis.ipynb
```

After running, all generated tables, charts, and the report will be saved inside:

```text
outputs/
```

---

## Main Output Files

| File | Purpose |
|---|---|
| `outputs/sentiment_performance.csv` | Main summary by sentiment |
| `outputs/account_sentiment_performance.csv` | Trader account performance by sentiment |
| `outputs/symbol_sentiment_performance.csv` | Symbol level performance by sentiment |
| `outputs/side_sentiment_performance.csv` | BUY vs SELL performance by sentiment |
| `outputs/weekday_sentiment_performance.csv` | Weekday level behavior |
| `outputs/summary_report.md` | Final analysis report |
| `outputs/merged_clean_trader_sentiment_data.csv` | Cleaned merged dataset |

---

## Strategy Recommendations

1. Use sentiment as a risk filter, not as a direct trading signal.
2. Be careful during Greed because it had strong average PnL but also the largest single loss.
3. Study BUY setups during Fear because that side sentiment pair had the best total PnL.
4. Do not rely only on win rate. Extreme Greed had the highest win rate but much lower total PnL.
5. Add symbol level filters because the best results were not evenly distributed across all symbols.
6. For production use, test shifted sentiment features to avoid timing assumptions.

---

## Limitations

This analysis has some important limits:

- It is historical analysis, not a guaranteed trading strategy.
- It does not prove sentiment caused the PnL differences.
- Some results are influenced by trade count differences across sentiment regimes.
- Large outlier trades heavily affect total PnL.
- A stricter live trading version should test sentiment with lagged dates.
- Risk adjusted analysis can be improved if size and notional exposure are standardized more carefully.

---

## Final Conclusion

Market sentiment does have a visible relationship with trader behavior and profitability in this dataset.

The most useful insight is not simply "trade during Fear" or "avoid Greed". The better takeaway is that sentiment can help decide how aggressive or cautious a trader should be with leverage, position size, side bias, and symbol selection.

Fear produced the largest total PnL, Greed produced the strongest average PnL, and Extreme Greed produced the best win rate. Since each regime leads on a different metric, the smartest use of sentiment is as part of a broader risk framework rather than as a standalone signal.
