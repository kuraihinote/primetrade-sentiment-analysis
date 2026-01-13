import math

import matplotlib.pyplot as plt
import pandas as pd


def load_data(hist_path: str, fgi_path: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    hist = pd.read_csv(hist_path)
    fgi = pd.read_csv(fgi_path)

    hist["Timestamp IST"] = pd.to_datetime(
        hist["Timestamp IST"], format="%d-%m-%Y %H:%M", errors="coerce"
    )
    hist["date"] = hist["Timestamp IST"].dt.date.astype("str")

    fgi["date"] = pd.to_datetime(fgi["date"]).dt.date.astype("str")

    merged = hist.merge(fgi[["date", "classification", "value"]], on="date", how="left")
    for col in ["Closed PnL", "Size USD", "Fee"]:
        merged[col] = pd.to_numeric(merged[col], errors="coerce")
    merged["win"] = merged["Closed PnL"] > 0

    return hist, fgi, merged


def compute_group_metrics(group: pd.DataFrame) -> pd.Series:
    pnl = group["Closed PnL"].dropna()
    trades = len(pnl)
    if trades == 0:
        return pd.Series(
            {
                "trades": 0,
                "total_pnl": 0.0,
                "avg_pnl": math.nan,
                "median_pnl": math.nan,
                "win_rate": math.nan,
                "gross_profit": 0.0,
                "gross_loss": 0.0,
                "profit_factor": math.nan,
                "pnl_std": math.nan,
                "sharpe": math.nan,
                "avg_size_usd": math.nan,
                "total_size_usd": math.nan,
                "roi": math.nan,
                "max_drawdown": math.nan,
                "active_days": 0,
                "trades_per_day": math.nan,
            }
        )

    total_pnl = pnl.sum()
    avg_pnl = pnl.mean()
    median_pnl = pnl.median()
    win_rate = (pnl > 0).mean()
    gross_profit = pnl[pnl > 0].sum()
    gross_loss = -pnl[pnl < 0].sum()
    profit_factor = gross_profit / gross_loss if gross_loss > 0 else math.nan

    pnl_std = pnl.std(ddof=0)
    sharpe = (avg_pnl / pnl_std) * math.sqrt(trades) if pnl_std > 0 else math.nan

    total_size = group["Size USD"].sum()
    avg_size = group["Size USD"].mean()
    roi = total_pnl / total_size if total_size > 0 else math.nan

    group_sorted = group.sort_values("Timestamp IST")
    equity = group_sorted["Closed PnL"].cumsum()
    running_max = equity.cummax()
    drawdown = equity - running_max
    max_drawdown = -drawdown.min() if len(drawdown) else math.nan

    active_days = group_sorted["date"].nunique()
    trades_per_day = trades / active_days if active_days > 0 else math.nan

    return pd.Series(
        {
            "trades": trades,
            "total_pnl": total_pnl,
            "avg_pnl": avg_pnl,
            "median_pnl": median_pnl,
            "win_rate": win_rate,
            "gross_profit": gross_profit,
            "gross_loss": gross_loss,
            "profit_factor": profit_factor,
            "pnl_std": pnl_std,
            "sharpe": sharpe,
            "avg_size_usd": avg_size,
            "total_size_usd": total_size,
            "roi": roi,
            "max_drawdown": max_drawdown,
            "active_days": active_days,
            "trades_per_day": trades_per_day,
        }
    )


def save_sentiment_chart(class_summary: pd.DataFrame) -> None:
    order = ["Extreme Fear", "Fear", "Neutral", "Greed", "Extreme Greed"]
    df = class_summary.reindex(order).dropna()
    if df.empty:
        return

    fig, ax1 = plt.subplots(figsize=(8, 4.5))
    ax1.bar(df.index, df["avg_pnl"], color="#4C78A8")
    ax1.set_ylabel("Avg PnL")
    ax1.set_xlabel("Sentiment")
    ax1.set_title("Avg PnL and Win Rate by Sentiment")
    ax1.grid(axis="y", alpha=0.25)

    ax2 = ax1.twinx()
    ax2.plot(df.index, df["win_rate"] * 100, color="#F58518", marker="o", linewidth=2)
    ax2.set_ylabel("Win Rate (%)")

    fig.tight_layout()
    fig.savefig("chart_sentiment_performance.png", dpi=150)
    plt.close(fig)


def save_coin_delta_chart(merged: pd.DataFrame, top_coins: list[str]) -> None:
    df = merged[merged["Coin"].isin(top_coins)]
    df = df[df["classification"].isin(["Extreme Fear", "Extreme Greed"])]
    agg = df.groupby(["Coin", "classification"]).agg(avg_pnl=("Closed PnL", "mean")).reset_index()
    pivot = agg.pivot(index="Coin", columns="classification", values="avg_pnl")
    if pivot.empty or "Extreme Fear" not in pivot.columns or "Extreme Greed" not in pivot.columns:
        return

    pivot["delta"] = pivot["Extreme Greed"] - pivot["Extreme Fear"]
    pivot = pivot.sort_values("delta", ascending=False)
    colors = ["#54A24B" if v >= 0 else "#E45756" for v in pivot["delta"].fillna(0)]

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.bar(pivot.index, pivot["delta"], color=colors)
    ax.axhline(0, color="#555555", linewidth=1)
    ax.set_ylabel("Avg PnL Delta (Extreme Greed - Extreme Fear)")
    ax.set_xlabel("Coin")
    ax.set_title("Sentiment Delta by Coin (Top 5 by Trades)")
    ax.grid(axis="y", alpha=0.25)

    fig.tight_layout()
    fig.savefig("chart_coin_sentiment_delta.png", dpi=150)
    plt.close(fig)


def main() -> None:
    _, _, merged = load_data("historical_data.csv", "fear_greed_index.csv")

    class_metrics = merged.groupby("classification").apply(compute_group_metrics)
    class_fees = merged.groupby("classification").agg(avg_fee=("Fee", "mean"))
    class_summary = class_metrics.join(class_fees).sort_values("trades", ascending=False)

    side_summary = (
        merged.groupby(["classification", "Side"])
        .agg(
            trades=("Closed PnL", "size"),
            total_pnl=("Closed PnL", "sum"),
            avg_pnl=("Closed PnL", "mean"),
            win_rate=("win", "mean"),
            avg_size_usd=("Size USD", "mean"),
        )
        .reset_index()
    )

    crossed_summary = (
        merged.groupby(["classification", "Crossed"])
        .agg(
            trades=("Closed PnL", "size"),
            total_pnl=("Closed PnL", "sum"),
            avg_pnl=("Closed PnL", "mean"),
            win_rate=("win", "mean"),
            avg_fee=("Fee", "mean"),
        )
        .reset_index()
    )

    merged["date_dt"] = pd.to_datetime(merged["date"])
    daily = (
        merged.groupby("date_dt")
        .agg(
            trades=("Closed PnL", "size"),
            total_pnl=("Closed PnL", "sum"),
            win_rate=("win", "mean"),
            avg_pnl=("Closed PnL", "mean"),
            total_size=("Size USD", "sum"),
            sentiment_value=("value", "first"),
            classification=("classification", "first"),
        )
        .dropna(subset=["sentiment_value"])
    )

    coin_counts = merged["Coin"].value_counts()
    top_coins = coin_counts.head(5).index.tolist()
    coin_summary_top = (
        merged.groupby(["Coin", "classification"])
        .agg(trades=("Closed PnL", "size"), total_pnl=("Closed PnL", "sum"), avg_pnl=("Closed PnL", "mean"))
        .reset_index()
    )
    coin_summary_top = coin_summary_top[coin_summary_top["Coin"].isin(top_coins)]

    acc_summary = (
        merged.groupby(["Account", "classification"])
        .agg(avg_pnl=("Closed PnL", "mean"), trades=("Closed PnL", "size"))
        .reset_index()
    )
    acc_pivot = acc_summary.pivot(index="Account", columns="classification", values="avg_pnl")
    acc_counts = acc_summary.pivot(index="Account", columns="classification", values="trades")
    if "Extreme Greed" in acc_pivot.columns and "Extreme Fear" in acc_pivot.columns:
        acc_pivot["fear_to_greed_delta"] = acc_pivot["Extreme Greed"] - acc_pivot["Extreme Fear"]
        mask = (acc_counts["Extreme Greed"] >= 50) & (acc_counts["Extreme Fear"] >= 50)
        top_sensitive = acc_pivot[mask].sort_values("fear_to_greed_delta", ascending=False).head(5)
    else:
        top_sensitive = pd.DataFrame()

    class_summary.to_csv("analysis_classification_summary.csv")
    side_summary.to_csv("analysis_side_summary.csv", index=False)
    crossed_summary.to_csv("analysis_crossed_summary.csv", index=False)
    coin_summary_top.to_csv("analysis_coin_summary_top.csv", index=False)
    if not top_sensitive.empty:
        top_sensitive.reset_index().to_csv("analysis_top_sensitive_accounts.csv", index=False)

    daily.reset_index().to_csv("analysis_daily_summary.csv", index=False)

    trader_metrics = (
        merged.dropna(subset=["classification"])
        .groupby(["Account", "classification"], group_keys=False)
        .apply(compute_group_metrics)
        .reset_index()
    )
    trader_metrics["profit_factor"] = trader_metrics["profit_factor"].replace([math.inf, -math.inf], math.nan)
    trader_metrics.to_csv("analysis_trader_metrics_by_sentiment.csv", index=False)

    min_trades = 30
    ranking_metrics = ["total_pnl", "sharpe", "profit_factor", "roi", "win_rate"]
    ranking_rows = []
    for sentiment, group in trader_metrics[trader_metrics["trades"] >= min_trades].groupby("classification"):
        for metric in ranking_metrics:
            ranked = group.dropna(subset=[metric]).nlargest(10, metric)
            for rank, (_, row) in enumerate(ranked.iterrows(), start=1):
                ranking_rows.append(
                    {
                        "classification": sentiment,
                        "metric": metric,
                        "rank": rank,
                        "Account": row["Account"],
                        "metric_value": row[metric],
                        "trades": row["trades"],
                    }
                )
    pd.DataFrame(ranking_rows).to_csv("analysis_trader_rankings.csv", index=False)

    pivot = trader_metrics.pivot(index="Account", columns="classification", values="avg_pnl")
    counts = trader_metrics.pivot(index="Account", columns="classification", values="trades")
    if "Extreme Fear" in pivot.columns and "Extreme Greed" in pivot.columns:
        mask = (counts["Extreme Fear"] >= min_trades) & (counts["Extreme Greed"] >= min_trades)
        contrarian = pivot.loc[mask, ["Extreme Fear", "Extreme Greed"]].copy()
        contrarian["contrarian_score"] = contrarian["Extreme Fear"] - contrarian["Extreme Greed"]
        contrarian.sort_values("contrarian_score", ascending=False).reset_index().to_csv(
            "analysis_trader_contrarian_scores.csv", index=False
        )

    valid = trader_metrics[trader_metrics["trades"] >= min_trades].copy()
    valid["positive_regime"] = (valid["avg_pnl"] > 0) & (valid["win_rate"] >= 0.5)
    consistency = (
        valid.groupby("Account")
        .agg(
            positive_regimes=("positive_regime", "sum"),
            regimes_covered=("classification", "nunique"),
            avg_pnl_all=("avg_pnl", "mean"),
            total_pnl_all=("total_pnl", "sum"),
            trades_all=("trades", "sum"),
        )
        .sort_values(["positive_regimes", "avg_pnl_all"], ascending=False)
    )
    consistency.head(50).reset_index().to_csv("analysis_trader_consistency.csv", index=False)

    save_sentiment_chart(class_summary)
    save_coin_delta_chart(merged, top_coins)

    corr_total_pnl = daily["total_pnl"].corr(daily["sentiment_value"])
    corr_win_rate = daily["win_rate"].corr(daily["sentiment_value"])
    corr_avg_pnl = daily["avg_pnl"].corr(daily["sentiment_value"])

    with open("analysis_summary.txt", "w") as f:
        f.write(f"corr_total_pnl={corr_total_pnl}\n")
        f.write(f"corr_win_rate={corr_win_rate}\n")
        f.write(f"corr_avg_pnl={corr_avg_pnl}\n")
        f.write("top_coins=" + ",".join(top_coins) + "\n")


if __name__ == "__main__":
    main()
