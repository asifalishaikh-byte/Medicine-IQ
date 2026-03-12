import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import requests
import json

# ─── PAGE CONFIG ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PharmaIQ — Inventory Intelligence",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── THEME & CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

:root {
    --bg:        #0C0E14;
    --surface:   #13151F;
    --card:      #191C28;
    --border:    #252836;
    --accent:    #4F8EF7;
    --accent2:   #34D17A;
    --warn:      #F5A623;
    --danger:    #EF4444;
    --text:      #E8EAF0;
    --muted:     #6B7280;
    --radius:    14px;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: var(--bg);
    color: var(--text);
}

/* Hide Streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1.5rem 2.5rem 2rem; max-width: 1600px; }

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border);
    padding-top: 0;
}
[data-testid="stSidebar"] .block-container { padding: 1rem 1.2rem; }

.sidebar-logo {
    font-family: 'Syne', sans-serif;
    font-size: 1.55rem;
    font-weight: 800;
    color: var(--accent);
    letter-spacing: -0.5px;
    margin-bottom: 0.25rem;
}
.sidebar-tagline {
    font-size: 0.72rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 1.6rem;
}
.sidebar-section {
    font-size: 0.68rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.8px;
    color: var(--muted);
    margin: 1.2rem 0 0.5rem;
}

/* ── PAGE HEADER ── */
.page-header {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    margin-bottom: 1.6rem;
    padding-bottom: 1rem;
    border-bottom: 1px solid var(--border);
}
.page-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.7rem;
    font-weight: 800;
    color: var(--text);
    margin: 0;
    letter-spacing: -0.5px;
}
.page-subtitle {
    font-size: 0.82rem;
    color: var(--muted);
    margin-top: 2px;
}
.timestamp {
    font-size: 0.75rem;
    color: var(--muted);
    text-align: right;
    line-height: 1.5;
}

/* ── KPI CARDS ── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 14px;
    margin-bottom: 1.6rem;
}
.kpi-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.1rem 1.2rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--accent-color, var(--accent));
    border-radius: var(--radius) var(--radius) 0 0;
}
.kpi-card:hover { border-color: var(--accent); }
.kpi-icon { font-size: 1.4rem; margin-bottom: 0.6rem; }
.kpi-value {
    font-family: 'Syne', sans-serif;
    font-size: 1.9rem;
    font-weight: 800;
    color: var(--text);
    line-height: 1;
    margin-bottom: 0.3rem;
}
.kpi-label {
    font-size: 0.73rem;
    color: var(--muted);
    text-transform: uppercase;
    letter-spacing: 0.8px;
    font-weight: 500;
}
.kpi-delta {
    font-size: 0.75rem;
    font-weight: 600;
    margin-top: 0.35rem;
}
.delta-warn  { color: var(--warn); }
.delta-danger{ color: var(--danger); }
.delta-good  { color: var(--accent2); }
.delta-info  { color: var(--accent); }

/* ── SECTION HEADINGS ── */
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: var(--text);
    margin: 0 0 0.8rem;
    display: flex;
    align-items: center;
    gap: 8px;
}
.section-title span { font-size: 1rem; }

/* ── ALERT BOX ── */
.alert-box {
    background: rgba(239,68,68,0.08);
    border: 1px solid rgba(239,68,68,0.3);
    border-left: 4px solid var(--danger);
    border-radius: var(--radius);
    padding: 1rem 1.2rem;
    margin-bottom: 0.7rem;
}
.alert-box h4 {
    font-family: 'Syne', sans-serif;
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--danger);
    margin: 0 0 0.3rem;
}
.alert-box p { font-size: 0.82rem; color: var(--muted); margin: 0; }

.warn-box {
    background: rgba(245,166,35,0.08);
    border: 1px solid rgba(245,166,35,0.3);
    border-left: 4px solid var(--warn);
    border-radius: var(--radius);
    padding: 1rem 1.2rem;
    margin-bottom: 0.7rem;
}
.warn-box h4 {
    font-family: 'Syne', sans-serif;
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--warn);
    margin: 0 0 0.3rem;
}
.warn-box p { font-size: 0.82rem; color: var(--muted); margin: 0; }

/* ── CHART CONTAINERS ── */
.chart-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1.2rem 1.4rem;
    margin-bottom: 1.2rem;
}

/* ── TABLE STYLES ── */
.styled-table thead th {
    background: var(--surface) !important;
    color: var(--muted) !important;
    font-size: 0.72rem !important;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}
.styled-table tbody td { font-size: 0.83rem !important; }

/* ── STATUS BADGES ── */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.3px;
}
.badge-danger  { background: rgba(239,68,68,0.15); color: #EF4444; }
.badge-warn    { background: rgba(245,166,35,0.15); color: #F5A623; }
.badge-success { background: rgba(52,209,122,0.15); color: #34D17A; }
.badge-info    { background: rgba(79,142,247,0.15); color: #4F8EF7; }

/* ── AI PANEL ── */
.ai-panel {
    background: linear-gradient(135deg, rgba(79,142,247,0.06) 0%, rgba(52,209,122,0.04) 100%);
    border: 1px solid rgba(79,142,247,0.2);
    border-radius: var(--radius);
    padding: 1.4rem;
}
.ai-panel-title {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: var(--accent);
    margin-bottom: 0.8rem;
    display: flex;
    align-items: center;
    gap: 8px;
}
.ai-response {
    font-size: 0.85rem;
    line-height: 1.7;
    color: #CBD5E0;
    white-space: pre-wrap;
}

/* ── DIVIDER ── */
.divider {
    border: none;
    border-top: 1px solid var(--border);
    margin: 1.2rem 0;
}

/* ── TABS ── */
[data-testid="stTabs"] [role="tab"] {
    font-family: 'DM Sans', sans-serif;
    font-size: 0.83rem;
    font-weight: 500;
    color: var(--muted);
    padding: 0.5rem 1rem;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
    color: var(--accent);
    border-bottom-color: var(--accent) !important;
}

/* ── DATAFRAME overrides ── */
[data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }
</style>
""", unsafe_allow_html=True)

# ─── PLOTLY THEME ─────────────────────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans", color="#9CA3AF", size=12),
    margin=dict(l=10, r=10, t=30, b=10),
    colorway=["#4F8EF7","#34D17A","#F5A623","#EF4444","#A78BFA","#38BDF8","#FB923C","#F472B6"],
    xaxis=dict(gridcolor="#252836", linecolor="#252836", zerolinecolor="#252836"),
    yaxis=dict(gridcolor="#252836", linecolor="#252836", zerolinecolor="#252836"),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#252836"),
)

# ─── LOAD DATA ────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    try:
        df = pd.read_csv("/mnt/user-data/uploads/maharashtra_pharmacy_inventory.csv")
    except FileNotFoundError:
        df = pd.read_csv("/mnt/user-data/outputs/maharashtra_pharmacy_inventory.csv")
    df["expiry_date"] = pd.to_datetime(df["expiry_date"])
    df["last_restock_date"] = pd.to_datetime(df["last_restock_date"])
    df["inventory_value"] = df["stock_quantity"] * df["medicine_cost_price"]
    df["potential_revenue"] = df["stock_quantity"] * df["medicine_selling_price"]
    df["days_of_stock"] = (df["stock_quantity"] / df["daily_sales"].replace(0, 1)).round(1)
    df["gross_margin_pct"] = ((df["medicine_selling_price"] - df["medicine_cost_price"]) / df["medicine_selling_price"] * 100).round(1)
    return df

df_full = load_data()

# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo">💊 PharmaIQ</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-tagline">Inventory Intelligence Platform</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section">🏙 Store Filters</div>', unsafe_allow_html=True)
    cities = ["All Cities"] + sorted(df_full["store_city"].unique().tolist())
    sel_city = st.selectbox("City", cities)

    if sel_city != "All Cities":
        stores = ["All Stores"] + sorted(df_full[df_full["store_city"] == sel_city]["store_id"].unique().tolist())
    else:
        stores = ["All Stores"] + sorted(df_full["store_id"].unique().tolist())
    sel_store = st.selectbox("Store ID", stores)

    st.markdown('<div class="sidebar-section">💊 Medicine Filters</div>', unsafe_allow_html=True)
    cats = ["All Categories"] + sorted(df_full["medicine_category"].unique().tolist())
    sel_cat = st.selectbox("Category", cats)

    suppliers = ["All Suppliers"] + sorted(df_full["supplier_name"].unique().tolist())
    sel_supplier = st.selectbox("Supplier", suppliers)

    st.markdown('<div class="sidebar-section">⚠️ Alert Thresholds</div>', unsafe_allow_html=True)
    expiry_threshold = st.slider("Expiry alert (days)", 7, 60, 30)
    low_stock_days   = st.slider("Low stock (days of cover)", 1, 14, 7)

    st.markdown("---")
    st.markdown(f'<div style="font-size:0.7rem;color:#6B7280;">📅 Data refreshed<br>{datetime.now().strftime("%d %b %Y, %H:%M")}</div>', unsafe_allow_html=True)

# ─── APPLY FILTERS ────────────────────────────────────────────────────────────
df = df_full.copy()
if sel_city     != "All Cities":      df = df[df["store_city"] == sel_city]
if sel_store    != "All Stores":      df = df[df["store_id"] == sel_store]
if sel_cat      != "All Categories":  df = df[df["medicine_category"] == sel_cat]
if sel_supplier != "All Suppliers":   df = df[df["supplier_name"] == sel_supplier]

# Recompute dynamic thresholds from sliders
df_expiring   = df[df["days_until_expiry"] <= expiry_threshold]
df_low_stock  = df[(df["stock_quantity"] > 0) & (df["days_of_stock"] <= low_stock_days)]
df_out        = df[df["stock_quantity"] == 0]
df_overstock  = df[df["stock_status"] == "Overstock"]

# ─── PAGE HEADER ──────────────────────────────────────────────────────────────
filter_label = f"{sel_city} › {sel_store}" if sel_store != "All Stores" else (sel_city if sel_city != "All Cities" else "All Maharashtra Stores")
st.markdown(f"""
<div class="page-header">
  <div>
    <p class="page-title">Inventory Intelligence Dashboard</p>
    <p class="page-subtitle">Maharashtra Pharmacy Chain · {filter_label}
      {f' · {sel_cat}' if sel_cat != 'All Categories' else ''}</p>
  </div>
  <div class="timestamp">
    {datetime.now().strftime("%A, %d %B %Y")}<br>
    <span style="color:#4F8EF7;font-weight:600;">{len(df):,} records in view</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ─── KPI CARDS ────────────────────────────────────────────────────────────────
total_sku        = df["medicine_name"].nunique()
total_stock      = df["stock_quantity"].sum()
total_inv_value  = df["inventory_value"].sum()
expiring_count   = len(df_expiring)
low_stock_count  = len(df_low_stock)
out_count        = len(df_out)
overstock_count  = len(df_overstock)
avg_margin       = df["gross_margin_pct"].mean()
at_risk_value    = df_expiring["inventory_value"].sum()
stores_count     = df["store_id"].nunique()

c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    st.markdown(f"""
    <div class="kpi-card" style="--accent-color:#4F8EF7">
      <div class="kpi-icon">🏪</div>
      <div class="kpi-value">{stores_count}</div>
      <div class="kpi-label">Active Stores</div>
      <div class="kpi-delta delta-info">{total_sku} unique SKUs</div>
    </div>""", unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="kpi-card" style="--accent-color:#34D17A">
      <div class="kpi-icon">📦</div>
      <div class="kpi-value">{total_stock:,.0f}</div>
      <div class="kpi-label">Units in Stock</div>
      <div class="kpi-delta delta-good">₹{total_inv_value/1e6:.1f}M inventory value</div>
    </div>""", unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="kpi-card" style="--accent-color:#EF4444">
      <div class="kpi-icon">⚠️</div>
      <div class="kpi-value">{expiring_count:,}</div>
      <div class="kpi-label">Expiring ≤{expiry_threshold}d</div>
      <div class="kpi-delta delta-danger">₹{at_risk_value/1e3:.0f}K at risk</div>
    </div>""", unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="kpi-card" style="--accent-color:#F5A623">
      <div class="kpi-icon">📉</div>
      <div class="kpi-value">{low_stock_count + out_count:,}</div>
      <div class="kpi-label">Low / Out of Stock</div>
      <div class="kpi-delta delta-warn">{out_count} fully depleted</div>
    </div>""", unsafe_allow_html=True)

with c5:
    st.markdown(f"""
    <div class="kpi-card" style="--accent-color:#A78BFA">
      <div class="kpi-icon">💰</div>
      <div class="kpi-value">{avg_margin:.1f}%</div>
      <div class="kpi-label">Avg Gross Margin</div>
      <div class="kpi-delta delta-info">{overstock_count:,} overstock SKUs</div>
    </div>""", unsafe_allow_html=True)

# ─── TABS ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊  Overview", "⚠️  Alerts & Risks", "🏪  Store Analysis", "💊  Medicine Deep-Dive", "🤖  AI Insights"
])

# ════════════════════════════════════════════════════════════
# TAB 1 — OVERVIEW
# ════════════════════════════════════════════════════════════
with tab1:
    col_a, col_b = st.columns([1.1, 1])

    with col_a:
        st.markdown('<div class="section-title"><span>📦</span> Stock Status Distribution</div>', unsafe_allow_html=True)
        status_counts = df["stock_status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        color_map = {"In Stock":"#34D17A","Low Stock":"#F5A623","Overstock":"#4F8EF7","Out of Stock":"#EF4444"}
        fig = px.pie(status_counts, names="Status", values="Count",
                     color="Status", color_discrete_map=color_map,
                     hole=0.55)
        fig.update_traces(textposition="outside", textinfo="percent+label",
                          marker=dict(line=dict(color="#0C0E14", width=2)))
        fig.update_layout(**PLOTLY_LAYOUT, height=300,
                          annotations=[dict(text=f"<b>{len(df):,}</b><br>records", x=0.5, y=0.5,
                                            font=dict(size=13, color="#E8EAF0"), showarrow=False)])
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title"><span>🏷</span> Category Inventory Value (Top 10)</div>', unsafe_allow_html=True)
        cat_val = df.groupby("medicine_category")["inventory_value"].sum().nlargest(10).reset_index()
        cat_val.columns = ["Category","Value"]
        fig2 = px.bar(cat_val, x="Value", y="Category", orientation="h",
                      color="Value", color_continuous_scale=["#1e3a5f","#4F8EF7"])
        fig2.update_coloraxes(showscale=False)
        fig2.update_traces(marker_line_width=0)
        fig2.update_layout(**PLOTLY_LAYOUT, height=300,
                           yaxis=dict(categoryorder="total ascending", **PLOTLY_LAYOUT["yaxis"]),
                           xaxis_title="Inventory Value (₹)", yaxis_title="")
        st.plotly_chart(fig2, use_container_width=True)

    col_c, col_d = st.columns(2)

    with col_c:
        st.markdown('<div class="section-title"><span>🚀</span> Top 10 Selling Medicines (Daily Units)</div>', unsafe_allow_html=True)
        top_sellers = df.groupby("medicine_name")["daily_sales"].sum().nlargest(10).reset_index()
        top_sellers.columns = ["Medicine","Daily Sales"]
        fig3 = px.bar(top_sellers, x="Daily Sales", y="Medicine", orientation="h",
                      color="Daily Sales", color_continuous_scale=["#0d4c2e","#34D17A"])
        fig3.update_coloraxes(showscale=False)
        fig3.update_traces(marker_line_width=0)
        fig3.update_layout(**PLOTLY_LAYOUT, height=340,
                           yaxis=dict(categoryorder="total ascending", **PLOTLY_LAYOUT["yaxis"]),
                           xaxis_title="Total Daily Sales (all stores)", yaxis_title="")
        st.plotly_chart(fig3, use_container_width=True)

    with col_d:
        st.markdown('<div class="section-title"><span>🐢</span> Slowest Moving Medicines (Highest Days of Stock)</div>', unsafe_allow_html=True)
        slow = df[df["stock_quantity"] > 0].groupby("medicine_name")["days_of_stock"].mean().nlargest(10).reset_index()
        slow.columns = ["Medicine","Avg Days of Stock"]
        fig4 = px.bar(slow, x="Avg Days of Stock", y="Medicine", orientation="h",
                      color="Avg Days of Stock", color_continuous_scale=["#3b1e00","#F5A623"])
        fig4.update_coloraxes(showscale=False)
        fig4.update_traces(marker_line_width=0)
        fig4.update_layout(**PLOTLY_LAYOUT, height=340,
                           yaxis=dict(categoryorder="total ascending", **PLOTLY_LAYOUT["yaxis"]),
                           xaxis_title="Avg Days of Stock Cover", yaxis_title="")
        st.plotly_chart(fig4, use_container_width=True)

    # Supplier share
    st.markdown('<div class="section-title"><span>🏭</span> Supplier Contribution by Inventory Value</div>', unsafe_allow_html=True)
    sup_val = df.groupby("supplier_name")["inventory_value"].sum().reset_index()
    sup_val.columns = ["Supplier","Value"]
    sup_val = sup_val.sort_values("Value", ascending=False)
    fig5 = px.bar(sup_val, x="Supplier", y="Value",
                  color="Value", color_continuous_scale=["#1e1e3a","#A78BFA"])
    fig5.update_coloraxes(showscale=False)
    fig5.update_traces(marker_line_width=0)
    fig5.update_layout(**PLOTLY_LAYOUT, height=280,
                       xaxis_title="", yaxis_title="Inventory Value (₹)",
                       xaxis=dict(tickangle=-35, **PLOTLY_LAYOUT["xaxis"]))
    st.plotly_chart(fig5, use_container_width=True)


# ════════════════════════════════════════════════════════════
# TAB 2 — ALERTS & RISKS
# ════════════════════════════════════════════════════════════
with tab2:
    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        # Critical expiry alerts
        st.markdown('<div class="section-title"><span>🔴</span> Critical Expiry Alerts</div>', unsafe_allow_html=True)
        critical = df[df["expiry_risk"] == "High"].sort_values("days_until_expiry")
        if critical.empty:
            st.success("✅ No critical expiry items in current filter.")
        else:
            top_critical = critical[["medicine_name","medicine_category","store_id","store_city",
                                      "stock_quantity","days_until_expiry","inventory_value"]].head(10)
            for _, row in top_critical.iterrows():
                urgency = "EXPIRES TODAY" if row["days_until_expiry"] <= 3 else f"Expires in {int(row['days_until_expiry'])} days"
                st.markdown(f"""
                <div class="alert-box">
                  <h4>🚨 {row['medicine_name']} — {row['store_id']} ({row['store_city']})</h4>
                  <p>{urgency} &nbsp;|&nbsp; {int(row['stock_quantity'])} units &nbsp;|&nbsp;
                     ₹{row['inventory_value']:,.0f} at risk &nbsp;|&nbsp; {row['medicine_category']}</p>
                </div>""", unsafe_allow_html=True)
            if len(critical) > 10:
                st.caption(f"+ {len(critical)-10} more critical items in filtered view")

        # Medium expiry
        st.markdown('<div class="section-title" style="margin-top:1.2rem"><span>🟡</span> Medium Expiry Risk (31–90 days)</div>', unsafe_allow_html=True)
        medium = df[df["expiry_risk"] == "Medium"].sort_values("days_until_expiry")
        if medium.empty:
            st.success("✅ No medium expiry risk items.")
        else:
            top_med = medium[["medicine_name","medicine_category","store_id","days_until_expiry","stock_quantity"]].head(8)
            for _, row in top_med.iterrows():
                st.markdown(f"""
                <div class="warn-box">
                  <h4>⏳ {row['medicine_name']} — {row['store_id']}</h4>
                  <p>{int(row['days_until_expiry'])} days remaining · {int(row['stock_quantity'])} units · {row['medicine_category']}</p>
                </div>""", unsafe_allow_html=True)

    with col_right:
        # Expiry timeline chart
        st.markdown('<div class="section-title"><span>📅</span> Expiry Timeline (SKUs by Month)</div>', unsafe_allow_html=True)
        exp_df = df[df["expiry_date"] <= pd.Timestamp.now() + pd.DateOffset(months=6)].copy()
        if not exp_df.empty:
            exp_df["expiry_month"] = exp_df["expiry_date"].dt.to_period("M").astype(str)
            exp_timeline = exp_df.groupby("expiry_month")["inventory_value"].sum().reset_index()
            fig_exp = px.bar(exp_timeline, x="expiry_month", y="inventory_value",
                             color_discrete_sequence=["#EF4444"])
            fig_exp.update_traces(marker_line_width=0)
            fig_exp.update_layout(**PLOTLY_LAYOUT, height=250,
                                  xaxis_title="Month", yaxis_title="Inventory Value at Risk (₹)")
            st.plotly_chart(fig_exp, use_container_width=True)

        # Stock-out risk
        st.markdown('<div class="section-title" style="margin-top:0.8rem"><span>📉</span> Stock-out Risk (< 7 days cover)</div>', unsafe_allow_html=True)
        at_risk = df[(df["stock_quantity"] > 0) & (df["days_of_stock"] < 7)].copy()
        at_risk_cat = at_risk.groupby("medicine_category").size().reset_index(name="count").sort_values("count", ascending=False)
        if not at_risk_cat.empty:
            fig_risk = px.bar(at_risk_cat, x="count", y="medicine_category", orientation="h",
                              color="count", color_continuous_scale=["#3b0000","#EF4444"])
            fig_risk.update_coloraxes(showscale=False)
            fig_risk.update_traces(marker_line_width=0)
            fig_risk.update_layout(**PLOTLY_LAYOUT, height=280,
                                   yaxis=dict(categoryorder="total ascending", **PLOTLY_LAYOUT["yaxis"]),
                                   xaxis_title="# SKUs at risk", yaxis_title="")
            st.plotly_chart(fig_risk, use_container_width=True)

        # Out of stock table
        st.markdown('<div class="section-title" style="margin-top:0.8rem"><span>🚫</span> Out-of-Stock Items</div>', unsafe_allow_html=True)
        if df_out.empty:
            st.success("✅ No out-of-stock items in current filter.")
        else:
            oos = df_out[["store_id","store_city","medicine_name","medicine_category","daily_sales","last_restock_date"]].head(15)
            oos = oos.rename(columns={"store_id":"Store","store_city":"City","medicine_name":"Medicine",
                                       "medicine_category":"Category","daily_sales":"Daily Sales","last_restock_date":"Last Restocked"})
            st.dataframe(oos, use_container_width=True, hide_index=True)


# ════════════════════════════════════════════════════════════
# TAB 3 — STORE ANALYSIS
# ════════════════════════════════════════════════════════════
with tab3:
    # Store-level summary
    store_summary = df.groupby(["store_id","store_city"]).agg(
        total_stock=("stock_quantity","sum"),
        inventory_value=("inventory_value","sum"),
        low_stock_items=("stock_status", lambda x: (x=="Low Stock").sum()),
        out_of_stock=("stock_status", lambda x: (x=="Out of Stock").sum()),
        expiring_items=("expiry_risk", lambda x: (x=="High").sum()),
        overstock_items=("stock_status", lambda x: (x=="Overstock").sum()),
        avg_margin=("gross_margin_pct","mean"),
        unique_skus=("medicine_name","nunique"),
    ).reset_index().round(1)

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown('<div class="section-title"><span>🏙</span> Inventory Value by City</div>', unsafe_allow_html=True)
        city_val = df.groupby("store_city")["inventory_value"].sum().reset_index().sort_values("inventory_value", ascending=False)
        fig_city = px.bar(city_val, x="store_city", y="inventory_value",
                          color="inventory_value", color_continuous_scale=["#1a2a4a","#4F8EF7"])
        fig_city.update_coloraxes(showscale=False)
        fig_city.update_traces(marker_line_width=0)
        fig_city.update_layout(**PLOTLY_LAYOUT, height=280,
                               xaxis_title="", yaxis_title="Total Inventory Value (₹)",
                               xaxis=dict(tickangle=-35, **PLOTLY_LAYOUT["xaxis"]))
        st.plotly_chart(fig_city, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title"><span>⚠️</span> Alert Density by City</div>', unsafe_allow_html=True)
        city_alerts = df.groupby("store_city").agg(
            low_stock=("stock_status", lambda x: (x.isin(["Low Stock","Out of Stock"])).sum()),
            expiring=("expiry_risk", lambda x: (x=="High").sum())
        ).reset_index().sort_values("low_stock", ascending=False)
        fig_alerts = go.Figure()
        fig_alerts.add_trace(go.Bar(name="Low/Out of Stock", x=city_alerts["store_city"], y=city_alerts["low_stock"], marker_color="#F5A623"))
        fig_alerts.add_trace(go.Bar(name="Expiring (High)", x=city_alerts["store_city"], y=city_alerts["expiring"], marker_color="#EF4444"))
        fig_alerts.update_layout(**PLOTLY_LAYOUT, barmode="stack", height=280,
                                 xaxis=dict(tickangle=-35, **PLOTLY_LAYOUT["xaxis"]))
        st.plotly_chart(fig_alerts, use_container_width=True)

    # Store scoreboard
    st.markdown('<div class="section-title"><span>🏆</span> Store Health Scoreboard</div>', unsafe_allow_html=True)
    display_cols = ["store_id","store_city","unique_skus","total_stock","inventory_value",
                    "low_stock_items","out_of_stock","expiring_items","overstock_items","avg_margin"]
    display_labels = ["Store ID","City","SKUs","Total Stock","Inv. Value (₹)","Low Stock","Out of Stock","Expiring","Overstock","Avg Margin %"]

    ss = store_summary[display_cols].copy()
    ss.columns = display_labels
    ss["Inv. Value (₹)"] = ss["Inv. Value (₹)"].apply(lambda x: f"₹{x:,.0f}")

    st.dataframe(
        ss.sort_values("Out of Stock", ascending=False),
        use_container_width=True,
        hide_index=True,
        column_config={
            "Low Stock":    st.column_config.NumberColumn(format="%d ⚠️"),
            "Out of Stock": st.column_config.NumberColumn(format="%d 🚫"),
            "Expiring":     st.column_config.NumberColumn(format="%d 🔴"),
            "Overstock":    st.column_config.NumberColumn(format="%d 📦"),
            "Avg Margin %": st.column_config.ProgressColumn(min_value=0, max_value=40),
        }
    )


# ════════════════════════════════════════════════════════════
# TAB 4 — MEDICINE DEEP-DIVE
# ════════════════════════════════════════════════════════════
with tab4:
    col_a, col_b = st.columns([1, 1.2])

    with col_a:
        st.markdown('<div class="section-title"><span>💰</span> Gross Margin by Category</div>', unsafe_allow_html=True)
        margin_cat = df.groupby("medicine_category")["gross_margin_pct"].mean().reset_index().sort_values("gross_margin_pct", ascending=False)
        fig_margin = px.bar(margin_cat, x="gross_margin_pct", y="medicine_category", orientation="h",
                            color="gross_margin_pct", color_continuous_scale=["#0d3b2a","#34D17A"])
        fig_margin.update_coloraxes(showscale=False)
        fig_margin.update_traces(marker_line_width=0)
        fig_margin.update_layout(**PLOTLY_LAYOUT, height=380,
                                 yaxis=dict(categoryorder="total ascending", **PLOTLY_LAYOUT["yaxis"]),
                                 xaxis_title="Avg Gross Margin (%)", yaxis_title="")
        st.plotly_chart(fig_margin, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-title"><span>📊</span> Daily Sales vs Days of Stock (Scatter)</div>', unsafe_allow_html=True)
        scatter_df = df.groupby("medicine_name").agg(
            avg_daily_sales=("daily_sales","mean"),
            avg_days_stock=("days_of_stock","mean"),
            category=("medicine_category","first"),
            total_value=("inventory_value","sum"),
        ).reset_index()
        scatter_df = scatter_df[scatter_df["avg_days_stock"] < 200]  # filter extremes

        fig_scatter = px.scatter(scatter_df, x="avg_daily_sales", y="avg_days_stock",
                                 color="category", size="total_value",
                                 hover_name="medicine_name",
                                 size_max=25, opacity=0.8,
                                 labels={"avg_daily_sales":"Avg Daily Sales","avg_days_stock":"Avg Days of Stock"})
        fig_scatter.add_hline(y=14, line_dash="dash", line_color="#EF4444", annotation_text="14-day threshold")
        fig_scatter.update_layout(**PLOTLY_LAYOUT, height=380,
                                  legend=dict(font=dict(size=10), orientation="v"))
        st.plotly_chart(fig_scatter, use_container_width=True)

    # Overstock analysis
    st.markdown('<div class="section-title"><span>📦</span> Top Overstock Items (Value Tied Up)</div>', unsafe_allow_html=True)
    overstock_items = df[df["stock_status"]=="Overstock"].groupby("medicine_name").agg(
        total_value=("inventory_value","sum"),
        stores_affected=("store_id","nunique"),
        avg_days_stock=("days_of_stock","mean"),
        category=("medicine_category","first"),
    ).reset_index().nlargest(15,"total_value")
    overstock_items["total_value_fmt"] = overstock_items["total_value"].apply(lambda x: f"₹{x:,.0f}")
    overstock_items["avg_days_stock"] = overstock_items["avg_days_stock"].round(0).astype(int)

    st.dataframe(
        overstock_items[["medicine_name","category","stores_affected","avg_days_stock","total_value_fmt"]].rename(
            columns={"medicine_name":"Medicine","category":"Category","stores_affected":"Stores",
                     "avg_days_stock":"Avg Days Stock","total_value_fmt":"Value Tied Up"}),
        use_container_width=True, hide_index=True
    )

    # Price vs Sales heatmap
    st.markdown('<div class="section-title"><span>🔥</span> Category Sales × Price Range Heatmap</div>', unsafe_allow_html=True)
    df["price_bucket"] = pd.cut(df["medicine_selling_price"],
                                 bins=[0,50,150,300,600,5000],
                                 labels=["₹0–50","₹50–150","₹150–300","₹300–600","₹600+"])
    heat_data = df.groupby(["medicine_category","price_bucket"], observed=True)["daily_sales"].sum().reset_index()
    heat_pivot = heat_data.pivot(index="medicine_category", columns="price_bucket", values="daily_sales").fillna(0)
    fig_heat = px.imshow(heat_pivot, color_continuous_scale="Blues",
                         labels=dict(x="Price Range", y="Category", color="Daily Sales"),
                         aspect="auto")
    fig_heat.update_layout(**PLOTLY_LAYOUT, height=420,
                           coloraxis_colorbar=dict(title="Daily Sales"))
    st.plotly_chart(fig_heat, use_container_width=True)


# ════════════════════════════════════════════════════════════
# TAB 5 — AI INSIGHTS
# ════════════════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="ai-panel">', unsafe_allow_html=True)
    st.markdown('<div class="ai-panel-title">🤖 AI Inventory Analyst</div>', unsafe_allow_html=True)
    st.markdown("Ask natural-language questions about your inventory. The AI has access to aggregated metrics from your current filtered view.", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Quick prompts
    st.markdown("**⚡ Quick questions:**")
    qcol1, qcol2, qcol3 = st.columns(3)
    quick_prompts = {
        "🚨 Biggest risks right now?": "Based on the inventory data, what are the top 3 biggest risks I should act on immediately? Be specific with numbers.",
        "💰 Where is cash tied up?": "Which medicine categories or specific medicines have the most capital tied up in overstock? Suggest actions to free up cash.",
        "📋 Weekly action plan": "Create a prioritized weekly action plan for the pharmacy operations manager based on the inventory metrics provided.",
    }
    selected_prompt = None
    with qcol1:
        if st.button("🚨 Biggest risks right now?", use_container_width=True):
            selected_prompt = quick_prompts["🚨 Biggest risks right now?"]
    with qcol2:
        if st.button("💰 Where is cash tied up?", use_container_width=True):
            selected_prompt = quick_prompts["💰 Where is cash tied up?"]
    with qcol3:
        if st.button("📋 Weekly action plan", use_container_width=True):
            selected_prompt = quick_prompts["📋 Weekly action plan"]

    user_question = st.text_area(
        "Or ask your own question:",
        value=selected_prompt if selected_prompt else "",
        placeholder="e.g. Which stores in Mumbai have the highest expiry risk? What should I reorder this week?",
        height=90,
    )

    ask_col, _ = st.columns([1, 3])
    with ask_col:
        ask_btn = st.button("Ask AI ✨", type="primary", use_container_width=True)

    if ask_btn and user_question.strip():
        # Build context summary
        context = f"""
You are a senior pharmacy supply chain analyst. Analyze the following inventory snapshot and answer the user's question with clear, actionable recommendations.

CURRENT INVENTORY SNAPSHOT (filtered view):
- Total records: {len(df):,}
- Active stores: {stores_count}
- Unique SKUs: {total_sku}
- Total units in stock: {total_stock:,}
- Total inventory value: ₹{total_inv_value/1e6:.2f}M
- Average gross margin: {avg_margin:.1f}%

ALERT COUNTS:
- Items expiring within {expiry_threshold} days: {expiring_count:,} (₹{at_risk_value/1e3:.0f}K at risk)
- Critical expiry (≤30 days): {len(df[df['expiry_risk']=='High']):,}
- Low stock items: {low_stock_count:,}
- Out of stock items: {out_count:,}
- Overstock items: {overstock_count:,}

TOP 5 MEDICINES BY DAILY SALES:
{df.groupby('medicine_name')['daily_sales'].sum().nlargest(5).to_string()}

TOP 5 CATEGORIES BY INVENTORY VALUE:
{df.groupby('medicine_category')['inventory_value'].sum().nlargest(5).round(0).to_string()}

TOP 5 EXPIRING MEDICINES (soonest):
{df[df['expiry_risk']=='High'].sort_values('days_until_expiry')[['medicine_name','store_city','days_until_expiry','stock_quantity','inventory_value']].head(5).to_string(index=False)}

TOP 5 OUT-OF-STOCK (highest daily sales loss):
{df[df['stock_quantity']==0].sort_values('daily_sales', ascending=False)[['medicine_name','store_city','daily_sales']].head(5).to_string(index=False)}

FILTER CONTEXT: City={sel_city}, Store={sel_store}, Category={sel_cat}, Supplier={sel_supplier}

USER QUESTION: {user_question}

Provide a concise, specific, and actionable response. Use numbers from the data. Format clearly with key points.
"""
        with st.spinner("🤖 Analyzing inventory data..."):
            try:
                resp = requests.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={"Content-Type": "application/json"},
                    json={
                        "model": "claude-sonnet-4-20250514",
                        "max_tokens": 1000,
                        "messages": [{"role": "user", "content": context}]
                    },
                    timeout=30
                )
                result = resp.json()
                ai_text = result["content"][0]["text"]
                st.markdown(f"""
                <div class="ai-panel">
                  <div class="ai-panel-title">🤖 AI Analysis</div>
                  <div class="ai-response">{ai_text}</div>
                </div>
                """, unsafe_allow_html=True)
            except Exception as e:
                st.error(f"AI request failed: {e}")

    elif ask_btn:
        st.warning("Please enter a question first.")

    # Static insights section
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-title"><span>💡</span> Automated Key Insights</div>', unsafe_allow_html=True)

    insight_col1, insight_col2 = st.columns(2)
    with insight_col1:
        worst_store = store_summary.nlargest(1, "expiring_items").iloc[0] if not store_summary.empty else None
        best_margin_cat = df.groupby("medicine_category")["gross_margin_pct"].mean().idxmax()
        worst_margin_cat = df.groupby("medicine_category")["gross_margin_pct"].mean().idxmin()
        top_supplier = df.groupby("supplier_name")["inventory_value"].sum().idxmax()

        st.markdown(f"""
        <div class="warn-box">
          <h4>📍 Highest Risk Store</h4>
          <p>{worst_store['store_id'] if worst_store is not None else 'N/A'} ({worst_store['store_city'] if worst_store is not None else ''}) —
          {int(worst_store['expiring_items']) if worst_store is not None else 0} items expiring soon,
          {int(worst_store['out_of_stock']) if worst_store is not None else 0} out-of-stock</p>
        </div>
        <div class="alert-box">
          <h4>📊 Margin Gap Alert</h4>
          <p>Highest margin: <b>{best_margin_cat}</b> |
             Lowest margin: <b>{worst_margin_cat}</b> — review pricing strategy</p>
        </div>
        """, unsafe_allow_html=True)

    with insight_col2:
        most_overstocked_cat = df[df["stock_status"]=="Overstock"].groupby("medicine_category")["inventory_value"].sum().idxmax() if not df[df["stock_status"]=="Overstock"].empty else "N/A"
        avg_days_to_expiry = df[df["expiry_risk"]=="High"]["days_until_expiry"].mean()

        st.markdown(f"""
        <div class="warn-box">
          <h4>💰 Capital Efficiency</h4>
          <p>Most overstocked category: <b>{most_overstocked_cat}</b><br>
             Top supplier by value: <b>{top_supplier}</b></p>
        </div>
        <div class="alert-box">
          <h4>⏱ Average Days to Expiry (High Risk)</h4>
          <p>{avg_days_to_expiry:.0f} days average for high-risk items — initiate discount/transfer protocols immediately</p>
        </div>
        """, unsafe_allow_html=True)
