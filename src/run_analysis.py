"""
Market Sentiment Driven Trader Performance Analysis on Hyperliquid

Run:
    python src/run_analysis.py

Expected files:
    data/historical_data.csv
    data/fear_greed_index.csv

If files are missing, the script attempts to download them using the assignment Google Drive IDs.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

HISTORICAL_FILE_ID = "1IAfLZwu6rJzyWKgBToqwSmmVYU6VbjVs"
FEAR_GREED_FILE_ID = "1PgQC0tO8XN-wqkNyghWc_-mnrYv_nhSf"

HISTORICAL_PATH = DATA_DIR / "historical_data.csv"
SENTIMENT_PATH = DATA_DIR / "fear_greed_index.csv"


def download_if_missing() -> None:
    """Download datasets from Google Drive if they are not already present."""
    DATA_DIR.mkdir(exist_ok=True)
    missing = [p for p in [HISTORICAL_PATH, SENTIMENT_PATH] if not p.exists()]
    if not missing:
        print("Data files already exist. Skipping download.")
        return

    try:
        import gdown
    except ImportError as exc:
        raise ImportError(
            "gdown is required for automatic download. Install with: pip install gdown\n"
            "Or manually place historical_data.csv and fear_greed_index.csv inside data/."
        ) from exc

    if not HISTORICAL_PATH.exists():
        print("Downloading historical trader data...")
        gdown.download(id=HISTORICAL_FILE_ID, output=str(HISTORICAL_PATH), quiet=False)

    if not SENTIMENT_PATH.exists():
        print("Downloading fear greed index data...")
        gdown.download(id=FEAR_GREED_FILE_ID, output=str(SENTIMENT_PATH), quiet=False)


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column names while preserving readability."""
    df = df.copy()
    df.columns = [
        re.sub(r"_+", "_", re.sub(r"[^0-9a-zA-Z]+", "_", c.strip())).strip("_")
        for c in df.columns
    ]
    return df


def find_col(df: pd.DataFrame, candidates: list[str]) -> Optional[str]:
    """Find a column using case insensitive exact names."""
    lower_map = {c.lower(): c for c in df.columns}
    for candidate in candidates:
        if candidate.lower() in lower_map:
            return lower_map[candidate.lower()]
    return None


def parse_mixed_datetime(series: pd.Series) -> pd.Series:
    """Parse timestamps that may be ISO strings, seconds, ms, us, or ns."""
    numeric = pd.to_numeric(series, errors="coerce")
    parsed = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")

    # Numeric timestamp handling based on magnitude.
    mask = numeric.notna()
    if mask.any():
        vals = numeric[mask].astype(float)
        unit = "s"
        median = vals.median()
        if median > 1e17:
            unit = "ns"
        elif median > 1e14:
            unit = "us"
        elif median > 1e11:
            unit = "ms"
        parsed.loc[mask] = pd.to_datetime(vals, unit=unit, errors="coerce")

    # String datetime fallback.
    str_mask = parsed.isna()
    if str_mask.any():
        parsed.loc[str_mask] = pd.to_datetime(series[str_mask], errors="coerce", infer_datetime_format=True)

    return parsed


def load_and_prepare() -> pd.DataFrame:
    """Load, clean, merge, and engineer features."""
    download_if_missing()

    trades = pd.read_csv(HISTORICAL_PATH)
    sentiment = pd.read_csv(SENTIMENT_PATH)

    trades = clean_column_names(trades)
    sentiment = clean_column_names(sentiment)

    time_col = find_col(trades, ["time", "timestamp", "datetime", "date"])
    date_col = find_col(sentiment, ["Date", "date", "timestamp"])
    class_col = find_col(sentiment, ["Classification", "classification", "sentiment"])

    if time_col is None:
        raise ValueError(f"Could not find time column in trader data. Columns: {trades.columns.tolist()}")
    if date_col is None or class_col is None:
        raise ValueError(f"Could not find Date/Classification columns in sentiment data. Columns: {sentiment.columns.tolist()}")

    trades["trade_time"] = parse_mixed_datetime(trades[time_col])
    trades["date"] = trades["trade_time"].dt.date

    sentiment["sentiment_date"] = pd.to_datetime(sentiment[date_col], errors="coerce")
    sentiment["date"] = sentiment["sentiment_date"].dt.date
    sentiment = sentiment.rename(columns={class_col: "sentiment"})
    sentiment["sentiment"] = sentiment["sentiment"].astype(str).str.strip()

    df = trades.merge(sentiment[["date", "sentiment"]], on="date", how="left")

    # Normalize commonly used columns.
    rename_map = {}
    for canonical, candidates in {
        "account": ["account", "wallet", "user", "address"],
        "symbol": ["symbol", "coin", "asset", "market"],
        "execution_price": ["execution_price", "execution_px", "price", "px"],
        "size": ["size", "sz", "qty", "quantity"],
        "side": ["side", "direction"],
        "start_position": ["start_position", "startposition", "start_pos"],
        "event": ["event", "type"],
        "closedPnL": ["closedPnL", "closed_pnl", "pnl", "closed_profit_loss"],
        "leverage": ["leverage", "lev"],
    }.items():
        found = find_col(df, candidates)
        if found is not None and found != canonical:
            rename_map[found] = canonical
    df = df.rename(columns=rename_map)

    for col in ["closedPnL", "size", "leverage", "execution_price", "start_position"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "closedPnL" not in df.columns:
        raise ValueError(f"closedPnL column not found. Available columns: {df.columns.tolist()}")

    if "size" in df.columns:
        df["pnl_per_unit_size"] = df["closedPnL"] / df["size"].replace(0, np.nan)
    else:
        df["pnl_per_unit_size"] = np.nan

    df["is_profitable"] = df["closedPnL"] > 0
    df["hour"] = df["trade_time"].dt.hour
    df["weekday"] = df["trade_time"].dt.day_name()

    if "side" in df.columns:
        df["side"] = df["side"].astype(str).str.upper().str.strip()
    if "symbol" in df.columns:
        df["symbol"] = df["symbol"].astype(str).str.upper().str.strip()

    df = df.dropna(subset=["closedPnL", "sentiment"])
    df = df.sort_values("trade_time")
    return df


def win_rate(x: pd.Series) -> float:
    return round((x > 0).mean() * 100, 2)


def make_summary_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    tables: dict[str, pd.DataFrame] = {}

    tables["sentiment_performance"] = df.groupby("sentiment", dropna=False).agg(
        total_trades=("closedPnL", "count"),
        total_pnl=("closedPnL", "sum"),
        avg_pnl=("closedPnL", "mean"),
        median_pnl=("closedPnL", "median"),
        win_rate_pct=("closedPnL", win_rate),
        pnl_std=("closedPnL", "std"),
        max_profit=("closedPnL", "max"),
        max_loss=("closedPnL", "min"),
        avg_pnl_per_size=("pnl_per_unit_size", "mean"),
    ).reset_index().sort_values("total_pnl", ascending=False)

    if "leverage" in df.columns:
        lev = df.groupby("sentiment").agg(avg_leverage=("leverage", "mean")).reset_index()
        tables["sentiment_performance"] = tables["sentiment_performance"].merge(lev, on="sentiment", how="left")

    if "account" in df.columns:
        tables["account_sentiment_performance"] = df.groupby(["account", "sentiment"]).agg(
            trades=("closedPnL", "count"),
            total_pnl=("closedPnL", "sum"),
            avg_pnl=("closedPnL", "mean"),
            win_rate_pct=("closedPnL", win_rate),
            avg_pnl_per_size=("pnl_per_unit_size", "mean"),
        ).reset_index().sort_values(["total_pnl", "trades"], ascending=False)

    if "symbol" in df.columns:
        tables["symbol_sentiment_performance"] = df.groupby(["symbol", "sentiment"]).agg(
            trades=("closedPnL", "count"),
            total_pnl=("closedPnL", "sum"),
            avg_pnl=("closedPnL", "mean"),
            win_rate_pct=("closedPnL", win_rate),
        ).reset_index().sort_values(["total_pnl", "trades"], ascending=False)

    if "side" in df.columns:
        tables["side_sentiment_performance"] = df.groupby(["side", "sentiment"]).agg(
            trades=("closedPnL", "count"),
            total_pnl=("closedPnL", "sum"),
            avg_pnl=("closedPnL", "mean"),
            win_rate_pct=("closedPnL", win_rate),
        ).reset_index().sort_values(["sentiment", "total_pnl"], ascending=[True, False])

    tables["weekday_sentiment_performance"] = df.groupby(["weekday", "sentiment"]).agg(
        trades=("closedPnL", "count"),
        total_pnl=("closedPnL", "sum"),
        avg_pnl=("closedPnL", "mean"),
        win_rate_pct=("closedPnL", win_rate),
    ).reset_index()

    return tables


def save_plot(path: Path) -> None:
    plt.tight_layout()
    plt.savefig(path, dpi=160, bbox_inches="tight")
    plt.close()


def make_charts(df: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> None:
    sentiment_perf = tables["sentiment_performance"].copy()

    plt.figure(figsize=(9, 5))
    sentiment_perf.sort_values("total_pnl").plot(x="sentiment", y="total_pnl", kind="bar", legend=False)
    plt.title("Total Closed PnL by Market Sentiment")
    plt.xlabel("Market Sentiment")
    plt.ylabel("Total Closed PnL")
    save_plot(OUTPUT_DIR / "total_pnl_by_sentiment.png")

    plt.figure(figsize=(9, 5))
    sentiment_perf.sort_values("win_rate_pct").plot(x="sentiment", y="win_rate_pct", kind="bar", legend=False)
    plt.title("Win Rate by Market Sentiment")
    plt.xlabel("Market Sentiment")
    plt.ylabel("Win Rate (%)")
    save_plot(OUTPUT_DIR / "win_rate_by_sentiment.png")

    if "avg_leverage" in sentiment_perf.columns:
        plt.figure(figsize=(9, 5))
        sentiment_perf.sort_values("avg_leverage").plot(x="sentiment", y="avg_leverage", kind="bar", legend=False)
        plt.title("Average Leverage by Market Sentiment")
        plt.xlabel("Market Sentiment")
        plt.ylabel("Average Leverage")
        save_plot(OUTPUT_DIR / "avg_leverage_by_sentiment.png")

    plt.figure(figsize=(9, 5))
    df.boxplot(column="closedPnL", by="sentiment", rot=45)
    plt.title("Closed PnL Distribution by Sentiment")
    plt.suptitle("")
    plt.xlabel("Market Sentiment")
    plt.ylabel("Closed PnL")
    save_plot(OUTPUT_DIR / "pnl_distribution_by_sentiment.png")

    if "side_sentiment_performance" in tables:
        pivot = tables["side_sentiment_performance"].pivot_table(
            index="side", columns="sentiment", values="avg_pnl", aggfunc="mean"
        )
        plt.figure(figsize=(10, 5))
        plt.imshow(pivot.fillna(0), aspect="auto")
        plt.xticks(range(len(pivot.columns)), pivot.columns, rotation=45, ha="right")
        plt.yticks(range(len(pivot.index)), pivot.index)
        plt.colorbar(label="Average PnL")
        plt.title("Average PnL by Side and Sentiment")
        save_plot(OUTPUT_DIR / "side_sentiment_avg_pnl_heatmap.png")

    if "symbol_sentiment_performance" in tables:
        top_symbols = tables["symbol_sentiment_performance"].groupby("symbol")["total_pnl"].sum().nlargest(10)
        plt.figure(figsize=(10, 5))
        top_symbols.sort_values().plot(kind="barh")
        plt.title("Top 10 Symbols by Total PnL")
        plt.xlabel("Total PnL")
        plt.ylabel("Symbol")
        save_plot(OUTPUT_DIR / "top_symbols_total_pnl.png")

    # Cumulative PnL through time.
    timeline = df.dropna(subset=["trade_time"]).copy()
    if not timeline.empty:
        timeline["cumulative_pnl"] = timeline["closedPnL"].cumsum()
        plt.figure(figsize=(11, 5))
        plt.plot(timeline["trade_time"], timeline["cumulative_pnl"])
        plt.title("Cumulative Closed PnL Over Time")
        plt.xlabel("Time")
        plt.ylabel("Cumulative Closed PnL")
        plt.xticks(rotation=30, ha="right")
        save_plot(OUTPUT_DIR / "cumulative_pnl_over_time.png")


def fmt_num(value: float, decimals: int = 2) -> str:
    if pd.isna(value):
        return "NA"
    return f"{value:,.{decimals}f}"


def generate_report(df: pd.DataFrame, tables: dict[str, pd.DataFrame]) -> str:
    sentiment_perf = tables["sentiment_performance"].copy()
    best_total = sentiment_perf.sort_values("total_pnl", ascending=False).iloc[0]
    best_win = sentiment_perf.sort_values("win_rate_pct", ascending=False).iloc[0]
    worst_loss = sentiment_perf.sort_values("max_loss", ascending=True).iloc[0]

    findings = [
        f"The strongest total PnL was observed during **{best_total['sentiment']}**, with total closed PnL of **{fmt_num(best_total['total_pnl'])}** across **{int(best_total['total_trades'])}** trades.",
        f"The highest win rate was observed during **{best_win['sentiment']}**, with a win rate of **{fmt_num(best_win['win_rate_pct'])}%**.",
        f"The largest single trade loss occurred during **{worst_loss['sentiment']}**, with a minimum closed PnL of **{fmt_num(worst_loss['max_loss'])}**.",
    ]

    if "avg_leverage" in sentiment_perf.columns:
        high_lev = sentiment_perf.sort_values("avg_leverage", ascending=False).iloc[0]
        findings.append(
            f"Average leverage was highest during **{high_lev['sentiment']}**, suggesting traders took more risk in that sentiment regime."
        )

    if "side_sentiment_performance" in tables:
        side_best = tables["side_sentiment_performance"].sort_values("total_pnl", ascending=False).iloc[0]
        findings.append(
            f"The best side sentiment combination was **{side_best['side']} during {side_best['sentiment']}**, generating total PnL of **{fmt_num(side_best['total_pnl'])}**."
        )

    if "symbol_sentiment_performance" in tables:
        symbol_best = tables["symbol_sentiment_performance"].sort_values("total_pnl", ascending=False).iloc[0]
        findings.append(
            f"The strongest symbol sentiment combination was **{symbol_best['symbol']} during {symbol_best['sentiment']}**, with total PnL of **{fmt_num(symbol_best['total_pnl'])}**."
        )

    report = f"""# Market Sentiment Driven Trader Performance Analysis on Hyperliquid

## Objective

The objective of this project is to analyze the relationship between Bitcoin market sentiment and trader performance on Hyperliquid. The analysis connects each trade with the daily Fear and Greed classification, then evaluates profitability, win rate, leverage behavior, symbol level performance, and account level performance across sentiment regimes.

## Dataset Summary

- Total merged trades used for analysis: **{len(df):,}**
- Date range: **{df['trade_time'].min()}** to **{df['trade_time'].max()}**
- Sentiment classes analyzed: **{', '.join(map(str, sentiment_perf['sentiment'].unique()))}**

## Methodology

1. Loaded Historical Hyperliquid Trader Data and Bitcoin Fear Greed Index data.
2. Cleaned timestamps and converted both datasets to a shared daily date field.
3. Merged trader records with daily market sentiment.
4. Converted PnL, size, leverage, and price columns into numeric fields.
5. Created risk and performance metrics such as win rate, PnL per unit size, average leverage, maximum loss, and PnL volatility.
6. Analyzed performance by sentiment, trader account, symbol, side, weekday, and risk profile.

## Key Performance Table

{sentiment_perf.to_markdown(index=False)}

## Key Findings

"""
    for idx, finding in enumerate(findings, start=1):
        report += f"{idx}. {finding}\n"

    report += """
## Trading Strategy Recommendations

1. Use sentiment as a risk filter, not as a standalone buy or sell signal.
2. Reduce leverage in sentiment regimes where maximum loss and PnL volatility are high.
3. Prioritize symbols that show positive historical PnL under the current sentiment class.
4. Track accounts that remain profitable across both Fear and Greed, because they may represent more robust trading behavior.
5. Use side based sentiment performance to decide whether long or short exposure has historically worked better under current market conditions.
6. Combine sentiment with position size, leverage, symbol, and account level performance before making allocation decisions.

## Output Files

The analysis script generates the following artifacts inside the `outputs/` folder:

- `sentiment_performance.csv`
- `account_sentiment_performance.csv`
- `symbol_sentiment_performance.csv`
- `side_sentiment_performance.csv`
- `weekday_sentiment_performance.csv`
- `total_pnl_by_sentiment.png`
- `win_rate_by_sentiment.png`
- `avg_leverage_by_sentiment.png`
- `pnl_distribution_by_sentiment.png`
- `side_sentiment_avg_pnl_heatmap.png`
- `top_symbols_total_pnl.png`
- `cumulative_pnl_over_time.png`

## Conclusion

Market sentiment has a measurable relationship with trader behavior and profitability. The most useful application is not simply trading more during Fear or Greed, but dynamically adjusting leverage, position size, side bias, and symbol selection based on historically observed performance in each sentiment regime.
"""
    return report


def main() -> None:
    df = load_and_prepare()
    df.to_csv(OUTPUT_DIR / "merged_clean_trader_sentiment_data.csv", index=False)

    tables = make_summary_tables(df)
    for name, table in tables.items():
        table.to_csv(OUTPUT_DIR / f"{name}.csv", index=False)

    make_charts(df, tables)

    report = generate_report(df, tables)
    (OUTPUT_DIR / "summary_report.md").write_text(report, encoding="utf-8")

    print("Analysis complete.")
    print(f"Rows analyzed: {len(df):,}")
    print(f"Outputs saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
