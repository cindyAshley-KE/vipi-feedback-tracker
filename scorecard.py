"""Vendor health scorecard.

Reads monthly orders and sales per vendor, scores every vendor out of 100 on
order activity, and writes a ranked scorecard (CSV and Markdown, plus an
optional chart).

Usage:
    python src/scorecard.py --input data/sample_vendor_monthly.csv
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pandas as pd

DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "config" / "weights.json"


def percent_rank(values: pd.Series) -> pd.Series:
    """Spreadsheet-style PERCENTRANK.INC: share of other values below each value.

    Truncated to 3 decimals, like Excel and Google Sheets, so results match the
    spreadsheet version of this scorecard.
    """
    vals = values.tolist()
    n = len(vals)
    if n < 2:
        return pd.Series([0.0] * n, index=values.index)
    return values.apply(lambda x: math.floor(sum(v < x for v in vals) / (n - 1) * 1000) / 1000)


def load_config(path: Path | str = DEFAULT_CONFIG) -> dict:
    cfg = json.loads(Path(path).read_text())
    total = sum(cfg["weights"].values())
    if total != 100:
        raise ValueError(f"Weights must add up to 100, got {total}")
    return cfg


def build_scorecard(df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Return one scored row per vendor, sorted best first.

    df columns: vendor_id, month (YYYY-MM), orders, sales_kes, sales_basis.
    Only rows whose sales_basis equals cfg['comparable_sales_basis'] are used for
    sales and average order value, because different months can be reported on
    different bases (for example, vendor amount vs customer-paid amount).
    """
    months = sorted(df["month"].unique())
    half = len(months) // 2
    early_months, recent_months = months[:half], months[half:]

    orders = df.pivot_table(index="vendor_id", columns="month", values="orders",
                            aggfunc="sum", fill_value=0).reindex(columns=months, fill_value=0)

    comparable = df[df["sales_basis"] == cfg["comparable_sales_basis"]]
    sales = comparable.groupby("vendor_id")["sales_kes"].sum().reindex(orders.index, fill_value=0)
    orders_comparable = (comparable.groupby("vendor_id")["orders"].sum()
                         .reindex(orders.index, fill_value=0))

    out = pd.DataFrame(index=orders.index)
    out["months_active"] = (orders > 0).sum(axis=1)
    out["orders"] = orders.sum(axis=1)
    out["sales_kes"] = sales
    out["avg_order_kes"] = (sales / orders_comparable.where(orders_comparable > 0)).fillna(0).round(0)
    out["orders_early"] = orders[early_months].sum(axis=1)
    out["orders_recent"] = orders[recent_months].sum(axis=1)
    out["trend"] = out.apply(
        lambda r: "Growing" if r.orders_recent > r.orders_early
        else ("Stable" if r.orders_recent == r.orders_early else "Declining"), axis=1)
    idx = {m: i + 1 for i, m in enumerate(months)}
    last_active = orders.apply(lambda r: max(idx[m] for m in months if r[m] > 0), axis=1)
    out["last_order_month"] = last_active.map({v: k for k, v in idx.items()})

    w = cfg["weights"]
    credit = cfg["momentum_credit"]
    out["pts_consistency"] = w["consistency"] * out["months_active"] / len(months)
    out["pts_volume"] = w["volume"] * percent_rank(out["orders"])
    out["pts_sales"] = w["sales"] * percent_rank(out["sales_kes"])
    out["pts_momentum"] = w["momentum"] * out["trend"].str.lower().map(credit)
    out["pts_recency"] = w["recency"] * (last_active - 1) / (len(months) - 1)
    pts = [c for c in out.columns if c.startswith("pts_")]
    out["score"] = out[pts].sum(axis=1).round(1)

    t = cfg["thresholds"]
    out["rating"] = out["score"].apply(
        lambda s: "Healthy" if s >= t["healthy"] else ("Watch" if s >= t["watch"] else "At risk"))
    out["alert"] = out["last_order_month"].apply(
        lambda m: "" if m == months[-1] else f"No orders in {months[-1]} (last: {m})")

    out = out.sort_values(["score", "orders"], ascending=False)
    out.insert(0, "rank", range(1, len(out) + 1))
    return out.reset_index()


def to_markdown(sc: pd.DataFrame, top: int = 10) -> str:
    cols = ["rank", "vendor_id", "months_active", "orders", "sales_kes", "trend", "score", "rating"]
    head = sc[cols].head(top)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in head.iterrows():
        lines.append("| " + " | ".join(f"{r[c]:,.0f}" if c == "sales_kes" else str(r[c]) for c in cols) + " |")
    return "\n".join(lines)


def plot_top(sc: pd.DataFrame, path: Path, top: int = 10) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"Healthy": "#2E7D32", "Watch": "#F9A825", "At risk": "#C62828"}
    d = sc.head(top).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(d["vendor_id"], d["score"], color=[colors[r] for r in d["rating"]])
    for y, (s, r) in enumerate(zip(d["score"], d["rating"])):
        ax.text(s + 1, y, f"{s:.1f}  {r}", va="center", fontsize=9)
    ax.set_xlim(0, 115)
    ax.set_xlabel("Health score (out of 100)")
    ax.set_title(f"Top {top} vendors by health score")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> None:
    p = argparse.ArgumentParser(description="Build a vendor health scorecard.")
    p.add_argument("--input", required=True, help="CSV with vendor_id, month, orders, sales_kes, sales_basis")
    p.add_argument("--config", default=str(DEFAULT_CONFIG), help="Weights and thresholds JSON")
    p.add_argument("--outdir", default="output", help="Where to write results")
    p.add_argument("--chart", default="docs/images/top10_scores.png", help="Chart path ('' to skip)")
    a = p.parse_args()

    cfg = load_config(a.config)
    sc = build_scorecard(pd.read_csv(a.input), cfg)

    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    sc.to_csv(out / "vendor_scorecard.csv", index=False)
    (out / "vendor_scorecard.md").write_text(to_markdown(sc, top=len(sc)) + "\n")
    if a.chart:
        plot_top(sc, Path(a.chart))
    print(sc["rating"].value_counts().to_string())
    print(f"\nWrote {out / 'vendor_scorecard.csv'}")


if __name__ == "__main__":
    main()
