import streamlit as st
import pandas as pd
import plotly.express as px

from src.database import (
    get_executive_kpis,
    get_rfm_data,
    get_monthly_sales,
    get_product_performance,
    get_country_performance,
    get_customer_performance
)


# ==================================================
# DESIGN TOKENS
# ==================================================

INK = "#141B2D"        # primary text
MUTED = "#6B7488"      # secondary text
NAVY = "#0C1322"       # sidebar / dark surfaces
GOLD = "#B8955A"       # signature accent
GOLD_SOFT = "#F3E9D4"
LINE = "#E6E9F1"
PEARL = "#F5F6FA"

CHART_COLORS = [
    "#1F3A5F",  # deep sapphire
    "#B8955A",  # champagne gold
    "#2F6F73",  # petrol teal
    "#7A5C8E",  # amethyst
    "#C4704F",  # copper
    "#6B7F99",  # steel
    "#8A9A5B",  # sage
    "#3B4252",  # slate
]

px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = CHART_COLORS


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="RetailPulse | Sales Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root {{
    --ink: {INK};
    --muted: {MUTED};
    --navy: {NAVY};
    --gold: {GOLD};
    --gold-soft: {GOLD_SOFT};
    --line: {LINE};
    --pearl: {PEARL};
}}

html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', sans-serif;
}}

.stApp {{
    background: linear-gradient(180deg, #FBFBFD 0%, var(--pearl) 100%);
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

[data-testid="stMainBlockContainer"] {{
    max-width: 1480px;
    padding-top: 2.4rem;
    padding-bottom: 4rem;
    color: var(--ink);
}}

/* ---------- Sidebar ---------- */

[data-testid="stSidebar"] {{
    background: linear-gradient(190deg, #111A2E 0%, var(--navy) 60%);
    border-right: 1px solid rgba(184, 149, 90, 0.25);
}}

[data-testid="stSidebar"] > div:first-child {{
    padding-top: 1.4rem;
}}

[data-testid="stSidebar"] [role="radiogroup"] {{
    gap: 0.25rem;
}}

[data-testid="stSidebar"] [role="radiogroup"] label {{
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 0.6rem 0.85rem;
    transition: background 160ms ease, border-color 160ms ease;
    width: 100%;
}}

/* hide the round radio dot, the highlighted row is the indicator */
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {{
    display: none;
}}

[data-testid="stSidebar"] [role="radiogroup"] label p {{
    color: #AEB8CE !important;
    font-weight: 500;
    font-size: 0.95rem;
}}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {{
    background: rgba(255, 255, 255, 0.05);
}}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
    background: rgba(184, 149, 90, 0.16);
    border-color: rgba(184, 149, 90, 0.55);
}}

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{
    color: #F6E9CC !important;
    font-weight: 600;
}}

[data-testid="stSidebar"] hr {{
    border-color: rgba(255, 255, 255, 0.09) !important;
}}

.rp-brand {{
    padding: 0.2rem 0.4rem 1.1rem 0.4rem;
}}

.rp-brand-name {{
    font-family: 'Cormorant Garamond', serif;
    font-size: 2rem;
    font-weight: 700;
    letter-spacing: 0.01em;
    color: #F6E9CC;
    line-height: 1;
}}

.rp-brand-sub {{
    margin-top: 0.45rem;
    font-size: 0.8rem;
    color: #8791A8;
}}

.rp-brand-rule {{
    width: 42px;
    height: 2px;
    margin-top: 0.9rem;
    background: var(--gold);
    border-radius: 2px;
}}

.rp-status {{
    display: flex;
    align-items: center;
    gap: 0.55rem;
    padding: 0.6rem 0.85rem;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    font-size: 0.85rem;
    color: #C9D1E3;
}}

.rp-dot {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #3DD598;
    box-shadow: 0 0 0 4px rgba(61, 213, 152, 0.16);
}}

.rp-dot.off {{
    background: #F0616D;
    box-shadow: 0 0 0 4px rgba(240, 97, 109, 0.16);
}}

.rp-side-foot {{
    font-size: 0.78rem;
    color: #6F7A93;
    padding: 0 0.4rem;
}}

/* ---------- Page header ---------- */

.rp-header {{
    margin-bottom: 1.6rem;
}}

.rp-title {{
    font-family: 'Cormorant Garamond', serif;
    font-size: 3rem;
    font-weight: 700;
    line-height: 1.05;
    letter-spacing: -0.01em;
    color: var(--ink);
    margin: 0;
}}

.rp-subtitle {{
    margin-top: 0.6rem;
    font-size: 1rem;
    color: var(--muted);
    max-width: 64ch;
}}

.rp-rule {{
    width: 64px;
    height: 3px;
    margin-top: 1.1rem;
    border-radius: 3px;
    background: linear-gradient(90deg, var(--gold), #E3CFA3);
}}

/* ---------- Section titles ---------- */

.rp-section {{
    font-family: 'Cormorant Garamond', serif;
    font-size: 1.75rem;
    font-weight: 700;
    color: var(--ink);
    margin: 2.2rem 0 0.9rem 0;
    letter-spacing: -0.005em;
}}

.rp-section-note {{
    color: var(--muted);
    font-size: 0.92rem;
    margin: -0.55rem 0 1rem 0;
}}

/* ---------- KPI cards ---------- */

.rp-kpi {{
    position: relative;
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 1.3rem 1.4rem 1.2rem 1.4rem;
    box-shadow: 0 1px 2px rgba(20, 27, 45, 0.04),
                0 12px 28px -12px rgba(20, 27, 45, 0.10);
    overflow: hidden;
    height: 100%;
}}

.rp-kpi::before {{
    content: "";
    position: absolute;
    left: 0;
    top: 1.2rem;
    bottom: 1.2rem;
    width: 3px;
    border-radius: 0 3px 3px 0;
    background: var(--gold);
}}

.rp-kpi-label {{
    font-size: 0.85rem;
    font-weight: 600;
    color: var(--muted);
}}

.rp-kpi-value {{
    font-family: 'Cormorant Garamond', serif;
    font-size: 2.4rem;
    font-weight: 700;
    line-height: 1.1;
    margin-top: 0.35rem;
    color: var(--ink);
    white-space: nowrap;
}}

.rp-kpi-note {{
    margin-top: 0.35rem;
    font-size: 0.8rem;
    color: #8B93A6;
}}

/* ---------- Insight callout ---------- */

.rp-insight {{
    background: linear-gradient(120deg, #131C31 0%, #1B2740 100%);
    border: 1px solid rgba(184, 149, 90, 0.35);
    border-radius: 18px;
    padding: 1.3rem 1.6rem;
    color: #E9EDF7;
    font-size: 1rem;
    line-height: 1.65;
    margin: 1.4rem 0 0.4rem 0;
}}

.rp-insight b {{
    color: #E9CF9A;
    font-weight: 700;
}}

/* ---------- Charts, tables, inputs ---------- */

[data-testid="stPlotlyChart"] {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 0.6rem;
    box-shadow: 0 1px 2px rgba(20, 27, 45, 0.04),
                0 12px 28px -14px rgba(20, 27, 45, 0.10);
}}

[data-testid="stDataFrame"] {{
    border: 1px solid var(--line);
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 10px 24px -16px rgba(20, 27, 45, 0.12);
}}

.stButton > button, .stDownloadButton > button {{
    border-radius: 12px;
    border: 1px solid var(--gold);
    background: linear-gradient(135deg, #16203A 0%, #0C1322 100%);
    color: #F6E9CC;
    font-weight: 600;
    padding: 0.65rem 1.3rem;
    transition: transform 160ms ease, box-shadow 160ms ease;
}}

.stButton > button:hover, .stDownloadButton > button:hover {{
    border-color: #D9B877;
    color: #FFFFFF;
    transform: translateY(-1px);
    box-shadow: 0 10px 22px -10px rgba(12, 19, 34, 0.55);
}}

[data-testid="stSelectbox"] > div > div,
[data-testid="stDateInput"] > div > div {{
    border-radius: 12px;
    border-color: var(--line);
    background: #FFFFFF;
}}

[data-testid="stWidgetLabel"] p {{
    font-weight: 600;
    color: var(--ink);
}}

hr {{
    border-color: var(--line) !important;
}}

[data-testid="stAlert"] {{
    border-radius: 14px;
}}

footer {{ visibility: hidden; }}

@media (max-width: 768px) {{
    [data-testid="stMainBlockContainer"] {{
        padding: 1.2rem 1rem 2.5rem;
    }}
    .rp-title {{ font-size: 2.2rem; }}
    .rp-kpi-value {{ font-size: 2rem; }}
}}

@media (prefers-reduced-motion: reduce) {{
    * {{ transition: none !important; }}
}}
</style>
""", unsafe_allow_html=True)


# ==================================================
# UI HELPERS
# ==================================================

def money(value):
    return f"£{value:,.2f}"


def money_compact(value):
    value = float(value)
    if abs(value) >= 1_000_000:
        return f"£{value / 1_000_000:,.2f}M"
    if abs(value) >= 10_000:
        return f"£{value / 1_000:,.1f}K"
    return f"£{value:,.2f}"


def page_header(title, subtitle):
    st.markdown(
        f"""
        <div class="rp-header">
            <h1 class="rp-title">{title}</h1>
            <div class="rp-subtitle">{subtitle}</div>
            <div class="rp-rule"></div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section(title, note=None):
    st.markdown(f'<div class="rp-section">{title}</div>', unsafe_allow_html=True)
    if note:
        st.markdown(f'<div class="rp-section-note">{note}</div>', unsafe_allow_html=True)


def kpi_row(items):
    """items = [(label, value, note_or_None), ...]"""
    columns = st.columns(len(items))
    for column, (label, value, note) in zip(columns, items):
        note_html = f'<div class="rp-kpi-note">{note}</div>' if note else ""
        column.markdown(
            f"""
            <div class="rp-kpi">
                <div class="rp-kpi-label">{label}</div>
                <div class="rp-kpi-value">{value}</div>
                {note_html}
            </div>
            """,
            unsafe_allow_html=True
        )


def insight(text):
    st.markdown(f'<div class="rp-insight">{text}</div>', unsafe_allow_html=True)


def style_chart(fig, height=430, show_legend=True):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Plus Jakarta Sans, sans-serif",
            color=INK,
            size=13
        ),
        title=dict(
            font=dict(family="Cormorant Garamond, serif", size=24, color=INK),
            x=0.015,
            xanchor="left"
        ),
        margin=dict(l=24, r=24, t=70, b=28),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title_text="",
            font=dict(size=12, color=MUTED)
        ),
        hoverlabel=dict(
            bgcolor=NAVY,
            bordercolor=GOLD,
            font=dict(family="Plus Jakarta Sans, sans-serif", color="#FFFFFF", size=13)
        )
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=LINE,
        tickfont=dict(color=MUTED),
        title_font=dict(color=MUTED)
    )
    fig.update_yaxes(
        gridcolor="#EDEFF5",
        zeroline=False,
        linecolor="rgba(0,0,0,0)",
        tickfont=dict(color=MUTED),
        title_font=dict(color=MUTED)
    )
    return fig


def show_chart(fig, **kwargs):
    st.plotly_chart(style_chart(fig, **kwargs), use_container_width=True)


# ==================================================
# CACHED DATABASE FUNCTIONS
# ==================================================

@st.cache_data(ttl=300)
def load_kpis():
    return get_executive_kpis()


@st.cache_data(ttl=300)
def load_rfm():
    return get_rfm_data()


@st.cache_data(ttl=300)
def load_monthly_sales(start_date=None, end_date=None):
    return get_monthly_sales(start_date, end_date)


@st.cache_data(ttl=300)
def load_products():
    return get_product_performance()


@st.cache_data(ttl=300)
def load_countries():
    return get_country_performance()


@st.cache_data(ttl=300)
def load_customers():
    return get_customer_performance()


# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.markdown(
    """
    <div class="rp-brand">
        <div class="rp-brand-name">RetailPulse</div>
        <div class="rp-brand-sub">Retail sales intelligence</div>
        <div class="rp-brand-rule"></div>
    </div>
    """,
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "Navigate",
    [
        "Executive Overview",
        "Sales Analytics",
        "Product Analytics",
        "Country Analytics",
        "Customer Analytics",
        "RFM Segmentation"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()


# ==================================================
# DATABASE STATUS
# ==================================================

try:
    if page == "Executive Overview":
        kpis = load_kpis()
        rfm = load_rfm().copy()

    elif page == "Sales Analytics":
        monthly_sales = load_monthly_sales()

    elif page == "Product Analytics":
        products = load_products().copy()

    elif page == "Country Analytics":
        countries = load_countries().copy()

    elif page == "Customer Analytics":
        customers = load_customers().copy()

    elif page == "RFM Segmentation":
        rfm = load_rfm().copy()

    st.sidebar.markdown(
        '<div class="rp-status"><span class="rp-dot"></span>Database connected</div>',
        unsafe_allow_html=True
    )

except Exception as error:
    st.sidebar.markdown(
        '<div class="rp-status"><span class="rp-dot off"></span>Database connection failed</div>',
        unsafe_allow_html=True
    )
    st.error(f"Unable to load dashboard data: {error}")
    st.stop()


# ==================================================
# EXECUTIVE OVERVIEW
# ==================================================

if page == "Executive Overview":

    page_header(
        "Executive Overview",
        "Your retail performance at a glance: revenue, orders, customers and segment health."
    )

    total_revenue = float(kpis["total_revenue"] or 0)
    total_orders = int(kpis["total_orders"] or 0)
    total_customers = int(kpis["total_customers"] or 0)
    total_units = int(kpis["total_units"] or 0)

    avg_order_value = (
        total_revenue / total_orders if total_orders else 0
    )

    kpi_row([
        ("Total revenue", money_compact(total_revenue), money(total_revenue)),
        ("Total orders", f"{total_orders:,}", None),
        ("Total customers", f"{total_customers:,}", None),
        ("Average order value", money(avg_order_value), None),
        ("Units sold", f"{total_units:,}", None),
    ])

    segment_summary = (
        rfm.groupby("customer_segment")
        .agg(Customers=("customer_id", "count"), Revenue=("monetary", "sum"))
        .reset_index()
    )

    if not segment_summary.empty:
        top_segment = segment_summary.sort_values("Revenue", ascending=False).iloc[0]
        total_segment_revenue = segment_summary["Revenue"].sum()
        share = (
            top_segment["Revenue"] / total_segment_revenue * 100
            if total_segment_revenue else 0
        )
        insight(
            f"<b>{top_segment['customer_segment']}</b> customers bring in "
            f"<b>{share:.1f}%</b> of customer revenue "
            f"from <b>{int(top_segment['Customers']):,}</b> customers."
        )

    section("Customer segments", "How your customer base and revenue are distributed.")

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            segment_summary,
            x="customer_segment",
            y="Customers",
            color="customer_segment",
            title="Customers by segment"
        )
        fig.update_layout(xaxis_title=None, yaxis_title="Customers")
        show_chart(fig, show_legend=False)

    with right:
        fig = px.pie(
            segment_summary,
            names="customer_segment",
            values="Revenue",
            hole=0.55,
            title="Revenue by segment"
        )
        fig.update_traces(
            textposition="inside",
            textinfo="percent",
            marker=dict(line=dict(color="#FFFFFF", width=2))
        )
        show_chart(fig)


# ==================================================
# SALES ANALYTICS
# ==================================================

elif page == "Sales Analytics":

    page_header(
        "Sales Analytics",
        "Track revenue and order trends over any period."
    )

    # Load monthly summary instead of all transactions
    all_months = load_monthly_sales()

    if all_months.empty:
        st.warning("No monthly sales data available.")
        st.stop()

    min_date = (
        pd.Period(all_months["month"].min(), freq="M")
        .start_time.date()
    )

    max_date = (
        pd.Period(all_months["month"].max(), freq="M")
        .end_time.date()
    )

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start date",
            value=min_date,
            min_value=min_date,
            max_value=max_date
        )

    with col2:
        end_date = st.date_input(
            "End date",
            value=max_date,
            min_value=min_date,
            max_value=max_date
        )

    if start_date > end_date:
        st.error("Start date cannot be after end date.")
        st.stop()

    monthly_sales = load_monthly_sales(
        start_date,
        end_date
    )

    if monthly_sales.empty:
        st.warning("No sales records found for this date range.")
        st.stop()

    total_revenue = monthly_sales["Revenue"].sum()
    total_orders = monthly_sales["Orders"].sum()
    total_units = monthly_sales["Units"].sum()

    avg_order_value = (
        total_revenue / total_orders if total_orders else 0
    )

    st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)

    kpi_row([
        ("Revenue", money_compact(total_revenue), money(total_revenue)),
        ("Orders", f"{total_orders:,.0f}", None),
        ("Units sold", f"{total_units:,.0f}", None),
        ("Average order value", money(avg_order_value), None),
    ])

    best_month = monthly_sales.loc[monthly_sales["Revenue"].idxmax()]
    insight(
        f"Your strongest month was <b>{best_month['month']}</b> with "
        f"<b>{money(best_month['Revenue'])}</b> in revenue "
        f"from <b>{best_month['Orders']:,.0f}</b> orders."
    )

    section("Monthly revenue", "Revenue performance month by month.")

    revenue_fig = px.line(
        monthly_sales,
        x="month",
        y="Revenue",
        markers=True,
        title="Monthly revenue performance"
    )
    revenue_fig.update_traces(
        line=dict(width=3, color=CHART_COLORS[0], shape="spline"),
        marker=dict(size=8, color=GOLD, line=dict(color="#FFFFFF", width=2)),
        fill="tozeroy",
        fillcolor="rgba(31, 58, 95, 0.07)"
    )
    revenue_fig.update_layout(xaxis_title=None, yaxis_title="Revenue (£)")
    show_chart(revenue_fig, show_legend=False, height=450)

    left, right = st.columns(2)

    with left:
        orders_fig = px.bar(
            monthly_sales,
            x="month",
            y="Orders",
            title="Orders per month"
        )
        orders_fig.update_traces(marker_color=CHART_COLORS[2])
        orders_fig.update_layout(xaxis_title=None, yaxis_title="Orders")
        show_chart(orders_fig, show_legend=False)

    with right:
        yearly_sales = (
            monthly_sales.assign(
                year=monthly_sales["month"].astype(str).str[:4]
            )
            .groupby("year", as_index=False)["Revenue"]
            .sum()
        )

        year_fig = px.bar(
            yearly_sales,
            x="year",
            y="Revenue",
            text_auto=".2s",
            title="Revenue by year"
        )
        year_fig.update_traces(marker_color=GOLD, textposition="outside")
        year_fig.update_layout(xaxis_title=None, yaxis_title="Revenue (£)")
        show_chart(year_fig, show_legend=False)

    section("Monthly sales report")

    st.dataframe(
        monthly_sales,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download sales report",
        monthly_sales.to_csv(index=False).encode("utf-8"),
        "retailpulse_sales_report.csv",
        "text/csv"
    )


# ==================================================
# PRODUCT ANALYTICS
# ==================================================

elif page == "Product Analytics":

    page_header(
        "Product Analytics",
        "See which products drive your revenue and volume."
    )

    kpi_row([
        ("Unique products", f"{products['stock_code'].nunique():,}", None),
        ("Total revenue", money_compact(products["Revenue"].sum()), money(products["Revenue"].sum())),
        ("Units sold", f"{products['Quantity'].sum():,.0f}", None),
    ])

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    top_n = st.slider(
        "Number of top products",
        5, 20, 10
    )

    top_products = products.head(top_n)

    if not top_products.empty:
        lead = top_products.iloc[0]
        share = lead["Revenue"] / products["Revenue"].sum() * 100
        insight(
            f"<b>{lead['description']}</b> is your top product, "
            f"generating <b>{money(lead['Revenue'])}</b> "
            f"(<b>{share:.1f}%</b> of product revenue)."
        )

    section(f"Top {top_n} by revenue")

    fig = px.bar(
        top_products.sort_values("Revenue"),
        x="Revenue",
        y="description",
        orientation="h",
        hover_data=["stock_code", "Orders", "Quantity"],
        title="Top products by revenue"
    )
    fig.update_traces(marker_color=CHART_COLORS[0])
    fig.update_layout(xaxis_title="Revenue (£)", yaxis_title=None)
    show_chart(fig, show_legend=False, height=max(430, top_n * 36 + 120))

    section(f"Top {top_n} by quantity")

    quantity_products = products.nlargest(
        top_n, "Quantity"
    )

    fig = px.bar(
        quantity_products.sort_values("Quantity"),
        x="Quantity",
        y="description",
        orientation="h",
        title="Best sellers by units"
    )
    fig.update_traces(marker_color=GOLD)
    fig.update_layout(xaxis_title="Units sold", yaxis_title=None)
    show_chart(fig, show_legend=False, height=max(430, top_n * 36 + 120))

    section("Product performance report")

    st.dataframe(
        products,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download product report",
        products.to_csv(index=False).encode("utf-8"),
        "retailpulse_product_report.csv",
        "text/csv"
    )


# ==================================================
# COUNTRY ANALYTICS
# ==================================================

elif page == "Country Analytics":

    page_header(
        "Country Analytics",
        "Compare sales performance across your markets."
    )

    countries["Revenue Share (%)"] = (
        countries["Revenue"] /
        countries["Revenue"].sum() * 100
    ).round(2)

    kpi_row([
        ("Countries", f"{len(countries):,}", None),
        ("Total revenue", money_compact(countries["Revenue"].sum()), money(countries["Revenue"].sum())),
        ("Top country", str(countries.iloc[0]["country"]), None),
    ])

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    top_n = st.slider(
        "Number of countries",
        5, 20, 10,
        key="country_top_n"
    )

    top_countries = countries.head(top_n)

    lead = countries.iloc[0]
    insight(
        f"<b>{lead['country']}</b> is your largest market with "
        f"<b>{lead['Revenue Share (%)']:.1f}%</b> of total revenue "
        f"(<b>{money(lead['Revenue'])}</b>)."
    )

    section("Revenue by country")

    left, right = st.columns([3, 2])

    with left:
        fig = px.bar(
            top_countries.sort_values("Revenue"),
            x="Revenue",
            y="country",
            orientation="h",
            title="Country-wise revenue"
        )
        fig.update_traces(marker_color=CHART_COLORS[0])
        fig.update_layout(xaxis_title="Revenue (£)", yaxis_title=None)
        show_chart(fig, show_legend=False, height=max(430, top_n * 36 + 120))

    with right:
        fig = px.pie(
            top_countries,
            names="country",
            values="Revenue",
            hole=0.55,
            title="Revenue share"
        )
        fig.update_traces(
            textposition="inside",
            textinfo="percent",
            marker=dict(line=dict(color="#FFFFFF", width=2))
        )
        show_chart(fig, height=max(430, top_n * 36 + 120))

    section("Country performance report")

    st.dataframe(
        countries,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download country report",
        countries.to_csv(index=False).encode("utf-8"),
        "retailpulse_country_report.csv",
        "text/csv"
    )


# ==================================================
# CUSTOMER ANALYTICS
# ==================================================

elif page == "Customer Analytics":

    page_header(
        "Customer Analytics",
        "Understand how your customers buy and spend."
    )

    customers["Average Order Value"] = (
        customers["Revenue"] /
        customers["Orders"].replace(0, pd.NA)
    ).fillna(0).round(2)

    kpi_row([
        ("Total customers", f"{len(customers):,}", None),
        ("Customer revenue", money_compact(customers["Revenue"].sum()), money(customers["Revenue"].sum())),
        ("Avg revenue per customer", money(customers["Revenue"].mean()), None),
        ("Avg orders per customer", f"{customers['Orders'].mean():.2f}", None),
    ])

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    top_n = st.slider(
        "Number of top customers",
        5, 20, 10,
        key="customer_top_n"
    )

    top_customers = customers.head(top_n)

    section(f"Top {top_n} customers by revenue")

    top_view = top_customers.copy()
    top_view["customer_id"] = top_view["customer_id"].astype(str)

    fig = px.bar(
        top_view.sort_values("Revenue"),
        x="Revenue",
        y="customer_id",
        orientation="h",
        hover_data=["Orders", "Units"],
        title="Highest revenue customers"
    )
    fig.update_traces(marker_color=CHART_COLORS[0])
    fig.update_layout(
        xaxis_title="Revenue (£)",
        yaxis_title="Customer ID",
        yaxis=dict(type="category")
    )
    show_chart(fig, show_legend=False, height=max(430, top_n * 36 + 120))

    section("Buying behaviour")

    left, right = st.columns(2)

    with left:
        fig = px.histogram(
            customers,
            x="Orders",
            nbins=30,
            title="Orders per customer"
        )
        fig.update_traces(marker_color=CHART_COLORS[2])
        fig.update_layout(xaxis_title="Orders", yaxis_title="Customers")
        show_chart(fig, show_legend=False)

    with right:
        fig = px.scatter(
            customers,
            x="Orders",
            y="Revenue",
            size="Units",
            hover_name="customer_id",
            title="Spending vs orders"
        )
        fig.update_traces(
            marker=dict(
                color=CHART_COLORS[3],
                opacity=0.65,
                line=dict(color="#FFFFFF", width=0.6)
            )
        )
        fig.update_layout(xaxis_title="Orders", yaxis_title="Revenue (£)")
        show_chart(fig, show_legend=False)

    section("Customer performance report")

    st.dataframe(
        customers,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download customer report",
        customers.to_csv(index=False).encode("utf-8"),
        "retailpulse_customer_report.csv",
        "text/csv"
    )


# ==================================================
# RFM SEGMENTATION
# ==================================================

elif page == "RFM Segmentation":

    page_header(
        "RFM Segmentation",
        "Find your most valuable customers by recency, frequency and spend."
    )

    kpi_row([
        ("Total customers", f"{len(rfm):,}", None),
        ("Customer segments", f"{rfm['customer_segment'].nunique()}", None),
        ("Total customer revenue", money_compact(rfm["monetary"].sum()), money(rfm["monetary"].sum())),
    ])

    segment_summary = (
        rfm.groupby("customer_segment")
        .agg(
            Customers=("customer_id", "count"),
            Revenue=("monetary", "sum"),
            Avg_Recency=("recency", "mean"),
            Avg_Frequency=("frequency", "mean"),
            Avg_Monetary=("monetary", "mean")
        )
        .reset_index()
    )

    if not segment_summary.empty:
        top_segment = segment_summary.sort_values("Revenue", ascending=False).iloc[0]
        share = top_segment["Revenue"] / segment_summary["Revenue"].sum() * 100
        insight(
            f"<b>{top_segment['customer_segment']}</b> is your highest-value segment, "
            f"contributing <b>{share:.1f}%</b> of revenue "
            f"with an average spend of <b>{money(top_segment['Avg_Monetary'])}</b> per customer."
        )

    section("Segment distribution")

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            segment_summary,
            x="customer_segment",
            y="Customers",
            color="customer_segment",
            title="Customers in each segment"
        )
        fig.update_layout(xaxis_title=None, yaxis_title="Customers")
        show_chart(fig, show_legend=False)

    with right:
        fig = px.pie(
            segment_summary,
            names="customer_segment",
            values="Revenue",
            hole=0.55,
            title="Revenue share by segment"
        )
        fig.update_traces(
            textposition="inside",
            textinfo="percent",
            marker=dict(line=dict(color="#FFFFFF", width=2))
        )
        show_chart(fig)

    section("Recency and frequency", "Bubble size shows how much each customer has spent.")

    fig = px.scatter(
        rfm,
        x="recency",
        y="frequency",
        color="customer_segment",
        size="monetary",
        hover_data=["customer_id", "monetary"],
        title="Recency vs frequency"
    )
    fig.update_traces(
        marker=dict(opacity=0.7, line=dict(color="#FFFFFF", width=0.6))
    )
    fig.update_layout(
        xaxis_title="Recency (days since last order)",
        yaxis_title="Frequency (orders)"
    )
    show_chart(fig, height=500)

    section("Segment performance summary")

    st.dataframe(
        segment_summary,
        use_container_width=True,
        hide_index=True
    )

    section("Customer RFM details")

    selected_segment = st.selectbox(
        "Filter by customer segment",
        ["All"] + sorted(
            rfm["customer_segment"].dropna().unique().tolist()
        )
    )

    if selected_segment != "All":
        filtered_rfm = rfm[
            rfm["customer_segment"] == selected_segment
        ]
    else:
        filtered_rfm = rfm

    st.dataframe(
        filtered_rfm,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download RFM report",
        filtered_rfm.to_csv(index=False).encode("utf-8"),
        "retailpulse_rfm_report.csv",
        "text/csv"
    )


# ==================================================
# FOOTER
# ==================================================

st.sidebar.divider()

st.sidebar.markdown(
    '<div class="rp-side-foot">Built with Python, MySQL and Streamlit</div>',
    unsafe_allow_html=True
)