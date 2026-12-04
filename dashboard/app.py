"""Streamlit dashboard for the E-Commerce Customer Behaviour Analysis project.

It does NOT process raw data. It only visualises the result files produced by the
Hadoop MapReduce jobs (./results/*.tsv, copied out of HDFS by run_hadoop.sh).

Run:  streamlit run dashboard/app.py
"""
import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

RESULTS = Path(os.environ.get("RESULTS_DIR") or Path(__file__).resolve().parent.parent / "results")
COLS = ["key", "orders", "units", "revenue"]

st.set_page_config(page_title="E-Commerce Analytics (Hadoop)", page_icon="🛒", layout="wide")


@st.cache_data
def load(dim: str, mtime: float) -> pd.DataFrame:
    # mtime in the signature makes the cache refresh when a job is re-run
    return pd.read_csv(RESULTS / f"{dim}.tsv", sep="\t", header=None, names=COLS)


def get(dim: str) -> pd.DataFrame:
    path = RESULTS / f"{dim}.tsv"
    if not path.exists():
        st.error(f"Missing {path.name}. Run `bash run_hadoop.sh` first.")
        st.stop()
    return load(dim, path.stat().st_mtime)


def inr(x: float) -> str:
    """Format a number the Indian way (lakh / crore)."""
    if x >= 1e7:
        return f"₹{x / 1e7:,.2f} Cr"
    if x >= 1e5:
        return f"₹{x / 1e5:,.2f} L"
    return f"₹{x:,.0f}"


product, category, customer = get("product"), get("category"), get("customer")
city, payment, month = get("city"), get("payment"), get("month").sort_values("key")

# ---------------------------------------------------------------- header
st.title("🛒 E-Commerce Customer Behaviour Analysis")
st.caption("Processed with Hadoop HDFS + MapReduce (Hadoop Streaming). "
           "This dashboard only displays the MapReduce output.")

# ---------------------------------------------------------------- KPIs
total_rev = category.revenue.sum()
total_orders = int(category.orders.sum())
total_units = int(category.units.sum())
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total revenue", inr(total_rev))
c2.metric("Total orders", f"{total_orders:,}")
c3.metric("Units sold", f"{total_units:,}")
c4.metric("Avg order value", f"₹{total_rev / total_orders:,.0f}")
c5.metric("Unique customers", f"{len(customer):,}")

st.divider()

# ---------------------------------------------------------------- products & categories
top_n = st.sidebar.slider("Top N products", 3, len(product), 10)
metric = st.sidebar.radio("Rank products by", ["revenue", "units", "orders"])
st.sidebar.markdown("---")
st.sidebar.caption("Data source: `results/*.tsv` written by the MapReduce jobs.")

left, right = st.columns(2)
with left:
    st.subheader(f"Top {top_n} products by {metric}")
    top = product.nlargest(top_n, metric).sort_values(metric)
    fig = px.bar(top, x=metric, y="key", orientation="h", labels={"key": "Product"})
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=420)
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Revenue by category")
    fig = px.pie(category, names="key", values="revenue", hole=0.45)
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=420)
    st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------- trend
st.subheader("Monthly sales trend")
fig = px.line(month, x="key", y="revenue", markers=True,
              labels={"key": "Month", "revenue": "Revenue (₹)"})
fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=360)
st.plotly_chart(fig, width="stretch")
best = month.loc[month.revenue.idxmax()]
st.info(f"Peak month: **{best.key}** with {inr(best.revenue)} in revenue.")

# ---------------------------------------------------------------- city & payment
left, right = st.columns(2)
with left:
    st.subheader("Revenue by city")
    fig = px.bar(city.sort_values("revenue", ascending=False), x="key", y="revenue",
                 labels={"key": "City", "revenue": "Revenue (₹)"})
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=360)
    st.plotly_chart(fig, width="stretch")
with right:
    st.subheader("Payment methods (orders)")
    fig = px.pie(payment, names="key", values="orders", hole=0.45)
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=360)
    st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------- customer segmentation
st.divider()
st.subheader("Customer segmentation (by total spending)")
cust = customer.rename(columns={"key": "customer_id", "revenue": "spent"}).copy()
hi, lo = cust.spent.quantile(0.80), cust.spent.quantile(0.40)
cust["segment"] = pd.cut(cust.spent, [-1, lo, hi, float("inf")],
                         labels=["Low value", "Medium value", "High value"])
st.caption(f"High value = top 20% of customers (spent ≥ ₹{hi:,.0f}); "
           f"Low value = bottom 40% (spent < ₹{lo:,.0f}).")
seg = cust.groupby("segment", observed=True).agg(
    customers=("customer_id", "count"), revenue=("spent", "sum"), avg_orders=("orders", "mean")
).reset_index()
seg["revenue_share_%"] = (seg.revenue / seg.revenue.sum() * 100).round(1)

left, right = st.columns([1, 1])
with left:
    fig = px.bar(seg, x="segment", y="revenue", color="segment", text="revenue_share_%",
                 labels={"revenue": "Revenue (₹)", "segment": ""})
    fig.update_traces(texttemplate="%{text}%", textposition="outside")
    fig.update_layout(showlegend=False, margin=dict(l=0, r=0, t=10, b=0), height=340)
    st.plotly_chart(fig, width="stretch")
with right:
    st.dataframe(seg.assign(revenue=seg.revenue.round(0), avg_orders=seg.avg_orders.round(1)),
                 hide_index=True, width="stretch")
    st.markdown("**Top 10 customers**")
    st.dataframe(cust.nlargest(10, "spent")[["customer_id", "orders", "units", "spent"]]
                 .assign(spent=lambda d: d.spent.round(0)),
                 hide_index=True, width="stretch")

with st.expander("Show raw MapReduce output (product)"):
    st.dataframe(product.sort_values("revenue", ascending=False), hide_index=True)
