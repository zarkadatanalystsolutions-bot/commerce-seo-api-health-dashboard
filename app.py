from datetime import date

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="E-Commerce Growth, SEO & API Performance Hub",
    page_icon="📈",
    layout="wide",
)

PLATFORMS = ["Shopify", "WordPress"]
TRAFFIC_SOURCES = ["Organic SEO", "Paid Ads", "Direct", "Social"]
ENDPOINTS = [
    "/api/products",
    "/api/checkout",
    "/api/orders",
    "/api/customers",
    "/api/search",
]


@st.cache_data

def generate_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Create reproducible monthly analytics and endpoint-monitoring samples."""
    rng = np.random.default_rng(42)
    end_date = pd.Timestamp.today().normalize()
    start_date = end_date - pd.DateOffset(months=12)
    dates = start_date + pd.to_timedelta(
        rng.integers(0, (end_date - start_date).days + 1, size=1_000), unit="D"
    )
    platforms = rng.choice(PLATFORMS, size=1_000)
    sources = rng.choice(
        TRAFFIC_SOURCES,
        size=1_000,
        p=[0.38, 0.24, 0.23, 0.15],
    )
    visitors = rng.integers(25, 401, size=1_000)
    conversion_rates = np.select(
        [sources == "Organic SEO", sources == "Paid Ads", sources == "Direct"],
        [0.045, 0.032, 0.052],
        default=0.027,
    )
    conversions = rng.binomial(visitors, conversion_rates)
    order_values = np.round(rng.lognormal(mean=4.25, sigma=0.35, size=1_000), 2)
    api_latency = np.clip(rng.gamma(shape=3.0, scale=105.0, size=1_000), 35, 950).round(1)
    error_rate = np.clip(rng.beta(a=1.5, b=35, size=1_000) * 100, 0, 15).round(2)

    analytics = pd.DataFrame(
        {
            "Date": dates,
            "Platform": platforms,
            "Traffic_Source": sources,
            "Visitors": visitors,
            "Conversions": conversions,
            "Order_Value": order_values,
            "API_Response_Time_ms": api_latency,
            "Error_Rate_Pct": error_rate,
        }
    )
    endpoint_samples = analytics[["Date", "Platform", "API_Response_Time_ms"]].copy()
    endpoint_samples["Endpoint"] = rng.choice(
        ENDPOINTS,
        size=len(analytics),
        p=[0.25, 0.20, 0.22, 0.16, 0.17],
    )
    endpoint_samples["API_Response_Time_ms"] += np.where(
        endpoint_samples["Endpoint"].eq("/api/checkout"), 170, 0
    )
    endpoint_samples["API_Response_Time_ms"] = endpoint_samples[
        "API_Response_Time_ms"
    ].clip(upper=1_200)
    return analytics, endpoint_samples


data, endpoint_data = generate_data()

st.title("E-Commerce Growth, SEO & API Performance Hub")
st.caption(
    "Shopify and WordPress performance, acquisition funnel, and API health "
    "in one view. All displayed data is synthetic."
)

with st.sidebar:
    st.header("Dashboard filters")
    selected_platforms = st.multiselect(
        "Platform", PLATFORMS, default=PLATFORMS
    )
    selected_sources = st.multiselect(
        "Traffic source", TRAFFIC_SOURCES, default=TRAFFIC_SOURCES
    )
    selected_dates = st.date_input(
        "Date range",
        value=(data["Date"].min().date(), data["Date"].max().date()),
        min_value=data["Date"].min().date(),
        max_value=data["Date"].max().date(),
    )

if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
else:
    start_date = end_date = selected_dates

filtered = data[
    data["Platform"].isin(selected_platforms)
    & data["Traffic_Source"].isin(selected_sources)
    & data["Date"].dt.date.between(start_date, end_date)
].copy()
endpoint_filtered = endpoint_data[
    endpoint_data["Platform"].isin(selected_platforms)
    & endpoint_data["Date"].dt.date.between(start_date, end_date)
].copy()

if filtered.empty:
    st.warning("No records match these filters. Update the selections to see results.")
    st.stop()

filtered["Revenue"] = filtered["Conversions"] * filtered["Order_Value"]
revenue = filtered["Revenue"].sum()
conversion_rate = filtered["Conversions"].sum() / filtered["Visitors"].sum() * 100
avg_latency = filtered["API_Response_Time_ms"].mean()
error_rate = filtered["Error_Rate_Pct"].mean()

kpi_columns = st.columns(4)
kpi_columns[0].metric("Total Sales", f"${revenue:,.0f}")
kpi_columns[1].metric("Conversion Rate", f"{conversion_rate:.2f}%")
kpi_columns[2].metric("Avg API Latency", f"{avg_latency:,.0f} ms")
kpi_columns[3].metric("API Error Rate", f"{error_rate:.2f}%")

chart_left, chart_right = st.columns(2)
with chart_left:
    st.subheader("Revenue by Traffic Source")
    revenue_by_source = (
        filtered.groupby("Traffic_Source", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )
    revenue_chart = px.bar(
        revenue_by_source,
        x="Traffic_Source",
        y="Revenue",
        color="Traffic_Source",
        labels={"Traffic_Source": "Traffic source", "Revenue": "Revenue ($)"},
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    revenue_chart.update_layout(showlegend=False, yaxis_tickprefix="$", yaxis_tickformat=",.0f")
    st.plotly_chart(revenue_chart, use_container_width=True)

with chart_right:
    st.subheader("Conversion Funnel")
    funnel = pd.DataFrame(
        {
            "Stage": ["Visitors", "Conversions"],
            "Count": [filtered["Visitors"].sum(), filtered["Conversions"].sum()],
        }
    )
    funnel_chart = px.funnel(
        funnel,
        x="Count",
        y="Stage",
        color="Stage",
        color_discrete_sequence=["#4C78A8", "#F58518"],
    )
    funnel_chart.update_layout(showlegend=False)
    st.plotly_chart(funnel_chart, use_container_width=True)

st.subheader("API Response Time Trend")
trend = (
    filtered.assign(Month=filtered["Date"].dt.to_period("M").dt.to_timestamp())
    .groupby(["Month", "Platform"], as_index=False)["API_Response_Time_ms"]
    .mean()
)
trend_chart = px.line(
    trend,
    x="Month",
    y="API_Response_Time_ms",
    color="Platform",
    markers=True,
    labels={"Month": "Month", "API_Response_Time_ms": "Average response time (ms)"},
    color_discrete_sequence=px.colors.qualitative.Set1,
)
trend_chart.add_hline(
    y=500,
    line_dash="dash",
    line_color="red",
    annotation_text="500 ms alert threshold",
)
st.plotly_chart(trend_chart, use_container_width=True)

st.subheader("Slow API Endpoints")
st.caption("Endpoints whose average response time exceeds 500 ms in the selected period.")
if endpoint_filtered.empty:
    st.info("No endpoint samples match the selected platform and date filters.")
else:
    slow_endpoints = (
        endpoint_filtered.groupby("Endpoint", as_index=False)
        .agg(
            Avg_Response_Time_ms=("API_Response_Time_ms", "mean"),
            Samples=("API_Response_Time_ms", "size"),
        )
        .query("Avg_Response_Time_ms > 500")
        .sort_values("Avg_Response_Time_ms", ascending=False)
    )
    if slow_endpoints.empty:
        st.success("No endpoints are above the 500 ms threshold.")
    else:
        slow_endpoints["Avg_Response_Time_ms"] = slow_endpoints[
            "Avg_Response_Time_ms"
        ].round(1)
        st.dataframe(slow_endpoints, hide_index=True, use_container_width=True)

st.caption("Synthetic sample: 1,000 records across the last 12 months.")
