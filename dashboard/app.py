# ============================================================
# SMART CITY PARKING OCCUPANCY & PRICING DASHBOARD  (v2 - Interactive)
# ============================================================
# Requirements: streamlit, pandas, plotly
#   pip install plotly
# ============================================================

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Optional fallback for the map if the data has no lat/lon columns
try:
    from src.visualization import plot_location_map
except Exception:
    plot_location_map = None


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Smart City Parking Dashboard",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

COLORWAY = ["#6C63FF", "#00C2A8", "#FF6B8B", "#FFB347", "#4DA8FF", "#9B5DE5", "#2EC4B6", "#F15BB5"]


# ============================================================
# 2. CUSTOM CSS  (works in both light & dark theme)
# ============================================================

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu, footer { visibility: hidden; }
.block-container { padding-top: 1.6rem; padding-bottom: 2rem; max-width: 1400px; }

/* ---------- Hero header ---------- */
.hero {
    background: linear-gradient(135deg, #6C63FF 0%, #4DA8FF 55%, #00C2A8 100%);
    border-radius: 22px;
    padding: 30px 36px;
    color: white;
    box-shadow: 0 12px 30px rgba(108, 99, 255, 0.30);
    margin-bottom: 22px;
}
.hero h1 { margin: 0; font-size: 34px; font-weight: 800; color: white; letter-spacing: -0.5px; }
.hero p  { margin: 6px 0 0 0; font-size: 16px; opacity: 0.92; color: white; }

/* ---------- KPI cards ---------- */
.kpi {
    background: linear-gradient(145deg, rgba(108,99,255,0.13), rgba(0,194,168,0.08));
    border: 1px solid rgba(128,128,128,0.20);
    border-radius: 18px;
    padding: 16px 18px;
    height: 100%;
    transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease;
}
.kpi:hover {
    transform: translateY(-5px);
    box-shadow: 0 14px 28px rgba(108,99,255,0.25);
    border-color: rgba(108,99,255,0.6);
}
.kpi-icon  { font-size: 26px; }
.kpi-label { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: .8px; opacity: .65; margin-top: 4px; }
.kpi-value { font-size: 26px; font-weight: 800; margin-top: 2px; }
.kpi-sub   { font-size: 12px; opacity: .6; margin-top: 2px; }

/* ---------- Insight pills ---------- */
.pill {
    display: inline-block;
    background: rgba(108,99,255,0.12);
    border: 1px solid rgba(108,99,255,0.35);
    border-radius: 999px;
    padding: 7px 16px;
    margin: 4px 8px 4px 0;
    font-size: 13.5px;
    font-weight: 500;
}

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 8px; }
.stTabs [data-baseweb="tab"] {
    height: 46px;
    border-radius: 12px 12px 0 0;
    padding: 0 18px;
    font-weight: 600;
}
.stTabs [aria-selected="true"] { background: rgba(108,99,255,0.14); }

/* ---------- Section title ---------- */
.section-title { font-size: 18px; font-weight: 700; margin: 2px 0 4px 0; }
.section-sub   { font-size: 13px; opacity: .6; margin-bottom: 6px; }

/* ---------- Containers with border (chart cards) ---------- */
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius: 18px; }
</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# 3. LOAD DATASET
# ============================================================

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_parking_data.csv"


@st.cache_data
def load_data():
    data = pd.read_csv(DATA_PATH, parse_dates=["timestamp"])
    data["facility_id"] = data["facility_id"].astype(str)
    data["date"] = data["timestamp"].dt.normalize()
    data["hour"] = data["timestamp"].dt.hour
    return data


try:
    df = load_data()
except FileNotFoundError:
    st.error("Cleaned dataset not found! Please check the data/processed folder.")
    st.stop()
except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()


# ============================================================
# 4. HELPERS
# ============================================================

def fmt_bdt(x: float) -> str:
    """Compact currency format: ৳1.25M, ৳32.4K ..."""
    if abs(x) >= 1_000_000:
        return f"৳{x / 1_000_000:.2f}M"
    if abs(x) >= 1_000:
        return f"৳{x / 1_000:.1f}K"
    return f"৳{x:,.0f}"


def kpi(icon, label, value, sub=""):
    return (
        f'<div class="kpi"><div class="kpi-icon">{icon}</div>'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-sub">{sub}</div></div>'
    )


def style(fig, height=380, title=None):
    """Apply a consistent modern look to every Plotly figure."""
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=10, t=50 if title else 20, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=13),
        colorway=COLORWAY,
        hoverlabel=dict(font_size=13),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    if title:
        fig.update_layout(title=dict(text=title, font=dict(size=16)))
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(128,128,128,0.15)")
    return fig


def section(title, sub=""):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<div class="section-sub">{sub}</div>', unsafe_allow_html=True)


def find_col(candidates):
    for c in candidates:
        if c in df.columns:
            return c
    return None


LAT_COL = find_col(["latitude", "lat", "Latitude", "LAT"])
LON_COL = find_col(["longitude", "lon", "lng", "Longitude", "LON"])


# ============================================================
# 5. HERO HEADER
# ============================================================

st.markdown(
    """
<div class="hero">
    <h1>🚗 Smart City Parking Dashboard</h1>
    <p>Interactive analysis of parking occupancy, pricing and revenue — hover, zoom, filter and explore.</p>
</div>
""",
    unsafe_allow_html=True,
)


# ============================================================
# 6. SIDEBAR FILTERS
# ============================================================

st.sidebar.markdown("## 🔍 Filters")
st.sidebar.caption("Customize the dashboard — every chart updates instantly.")

all_zones = sorted(df["zone_name"].dropna().unique())
selected_zones = st.sidebar.multiselect("📍 Zones", all_zones, default=all_zones)

zone_mask = df["zone_name"].isin(selected_zones)

all_facilities = sorted(df.loc[zone_mask, "facility_id"].dropna().unique())
selected_facilities = st.sidebar.multiselect("🏢 Facilities", all_facilities, default=all_facilities)

min_date = df["timestamp"].min().date()
max_date = df["timestamp"].max().date()
selected_dates = st.sidebar.date_input(
    "📅 Date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

hour_range = st.sidebar.slider("⏰ Hour of day", 0, 23, (0, 23))

alert_threshold = st.sidebar.slider(
    "🚨 High-occupancy alert (%)", 50, 100, 85,
    help="Facilities whose average occupancy is at or above this value are flagged.",
)

st.sidebar.divider()
st.sidebar.caption("Tip: use the toolbar on each chart to zoom, pan or download as PNG.")


# ============================================================
# 7. APPLY FILTERS
# ============================================================

filtered_df = df.copy()

if not selected_zones:
    filtered_df = filtered_df.iloc[0:0]
else:
    filtered_df = filtered_df[
        filtered_df["zone_name"].isin(selected_zones)
    ]

no_facility_selected = len(selected_facilities) == 0

if no_facility_selected:
    filtered_df = filtered_df.iloc[0:0]
else:
    filtered_df = filtered_df[
        filtered_df["facility_id"].isin(selected_facilities)
    ]

if isinstance(selected_dates, (tuple, list)):
    if len(selected_dates) == 2:
        start_date, end_date = selected_dates
        filtered_df = filtered_df[
            (filtered_df["date"] >= pd.Timestamp(start_date))
            & (filtered_df["date"] <= pd.Timestamp(end_date))
        ]
    elif len(selected_dates) == 1:
        filtered_df = filtered_df[filtered_df["date"] == pd.Timestamp(selected_dates[0])]

filtered_df = filtered_df[
    (filtered_df["hour"] >= hour_range[0]) & (filtered_df["hour"] <= hour_range[1])
]

if filtered_df.empty:
    st.warning("No data available for the selected filters. Please change your filter selection.")
    st.stop()

f = filtered_df


# ============================================================
# 8. KPI CARDS
# ============================================================

facility_capacity = f.groupby("facility_id")["capacity"].first().sum()
total_facilities = f["facility_id"].nunique()
total_zones = f["zone_name"].nunique()
average_occupancy = f["occupancy_percentage"].mean()
total_revenue = f["estimated_revenue_bdt"].sum()
average_hourly_rate = f["hourly_rate_bdt"].mean()
average_available_bays = f["available_bays"].mean()

if average_occupancy >= alert_threshold:
    occ_status = "🔴 Very busy"
elif average_occupancy >= 60:
    occ_status = "🟠 Moderately busy"
else:
    occ_status = "🟢 Comfortable"

k = st.columns(6)
cards = [
    ("🏢", "Facilities", f"{total_facilities:,}", f"across {total_zones} zones"),
    ("🅿️", "Total capacity", f"{facility_capacity:,.0f}", "parking bays"),
    ("📈", "Avg occupancy", f"{average_occupancy:.1f}%", occ_status),
    ("💰", "Est. revenue", fmt_bdt(total_revenue), f"{len(f):,} records"),
    ("💵", "Avg hourly rate", f"৳{average_hourly_rate:.1f}", "per hour"),
    ("🟩", "Avg free bays", f"{average_available_bays:.1f}", "available on average"),
]
for col, c in zip(k, cards):
    col.markdown(kpi(*c), unsafe_allow_html=True)

# ---------- Quick insights ----------
hourly_occ = f.groupby("hour")["occupancy_percentage"].mean()
peak_hour = int(hourly_occ.idxmax())
top_zone = f.groupby("zone_name")["estimated_revenue_bdt"].sum().idxmax()
fac_occ = f.groupby("facility_id")["occupancy_percentage"].mean()
busiest_fac = fac_occ.idxmax()
n_alert = int((fac_occ >= alert_threshold).sum())

st.markdown(
    f'<div style="margin-top:14px;">'
    f'<span class="pill">⏰ Peak hour: <b>{peak_hour:02d}:00</b> ({hourly_occ.max():.1f}%)</span>'
    f'<span class="pill">🏆 Top revenue zone: <b>{top_zone}</b></span>'
    f'<span class="pill">🔥 Busiest facility: <b>{busiest_fac}</b> ({fac_occ.max():.1f}%)</span>'
    f'<span class="pill">🚨 Facilities above {alert_threshold}%: <b>{n_alert}</b></span>'
    f"</div>",
    unsafe_allow_html=True,
)

st.write("")


# ============================================================
# 9. TABS
# ============================================================

tab_overview, tab_occ, tab_rev, tab_map, tab_data = st.tabs(
    ["🏠 Overview", "🅿️ Occupancy", "💰 Revenue & Pricing", "📍 Map", "🗂️ Data"]
)


# ------------------------------------------------------------
# TAB 1: OVERVIEW
# ------------------------------------------------------------
with tab_overview:
    c1, c2 = st.columns([2, 1])

    with c1:
        with st.container(border=True):
            section("📈 Daily Occupancy Trend", "Average occupancy per day with a 7-day moving average")
            daily = f.groupby("date")["occupancy_percentage"].mean().reset_index(name="occupancy")
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=daily["date"], y=daily["occupancy"], mode="lines+markers",
                name="Daily avg", line=dict(color="#6C63FF", width=3, shape="spline"),
                fill="tozeroy", fillcolor="rgba(108,99,255,0.12)",
                hovertemplate="%{x|%d %b %Y}<br><b>%{y:.1f}%</b><extra></extra>",
            ))
            if len(daily) >= 7:
                daily["ma7"] = daily["occupancy"].rolling(7).mean()
                fig.add_trace(go.Scatter(
                    x=daily["date"], y=daily["ma7"], mode="lines", name="7-day avg",
                    line=dict(color="#FF6B8B", width=2.5, dash="dash"),
                    hovertemplate="%{x|%d %b %Y}<br><b>%{y:.1f}%</b><extra></extra>",
                ))
            fig.add_hline(y=alert_threshold, line_dash="dot", line_color="#FFB347",
                          annotation_text=f"Alert {alert_threshold}%", annotation_position="top left")
            fig.update_yaxes(title="Occupancy (%)")
            st.plotly_chart(style(fig, 400), use_container_width=True, key="ov_daily")

    with c2:
        with st.container(border=True):
            section("💵 Revenue Share by Zone", "Click legend items to hide/show zones")
            zr = f.groupby("zone_name")["estimated_revenue_bdt"].sum().reset_index()
            fig = px.pie(zr, names="zone_name", values="estimated_revenue_bdt", hole=0.62,
                         color_discrete_sequence=COLORWAY)
            fig.update_traces(textposition="outside", textinfo="percent+label",
                              hovertemplate="<b>%{label}</b><br>৳%{value:,.0f}<br>%{percent}<extra></extra>")
            fig.update_layout(showlegend=False,
                              annotations=[dict(text=f"<b>{fmt_bdt(total_revenue)}</b><br>total", x=0.5, y=0.5,
                                                font_size=16, showarrow=False)])
            st.plotly_chart(style(fig, 400), use_container_width=True, key="ov_zone_rev")

    c3, c4 = st.columns(2)

    with c3:
        with st.container(border=True):
            section("🅿️ Capacity Utilization by Facility", "Average occupancy — red bars exceed the alert level")
            fu = fac_occ.sort_values().reset_index()
            fu.columns = ["facility_id", "occupancy"]
            fu["status"] = fu["occupancy"].apply(lambda v: "Above alert" if v >= alert_threshold else "Normal")
            fig = px.bar(fu, x="occupancy", y="facility_id", orientation="h", color="status",
                         color_discrete_map={"Normal": "#6C63FF", "Above alert": "#FF6B8B"},
                         text=fu["occupancy"].map(lambda v: f"{v:.1f}%"))
            fig.update_traces(textposition="outside", cliponaxis=False,
                              hovertemplate="<b>%{y}</b><br>%{x:.1f}% occupied<extra></extra>")
            fig.add_vline(x=alert_threshold, line_dash="dot", line_color="#FFB347")
            fig.update_xaxes(title="Avg occupancy (%)", range=[0, 110])
            fig.update_yaxes(title="", type="category")
            st.plotly_chart(style(fig, max(380, 26 * len(fu) + 120)), use_container_width=True, key="ov_util")

    with c4:
        with st.container(border=True):
            section("⏰ Hourly Estimated Revenue", "Which hours bring the most money?")
            hr = f.groupby("hour")["estimated_revenue_bdt"].sum().reset_index()
            fig = px.bar(hr, x="hour", y="estimated_revenue_bdt", color="estimated_revenue_bdt",
                         color_continuous_scale=["#4DA8FF", "#6C63FF", "#9B5DE5"])
            fig.update_traces(hovertemplate="<b>%{x}:00</b><br>৳%{y:,.0f}<extra></extra>")
            fig.update_coloraxes(showscale=False)
            fig.update_xaxes(title="Hour of day", dtick=1)
            fig.update_yaxes(title="Revenue (৳)")
            st.plotly_chart(style(fig, 400), use_container_width=True, key="ov_hourly_rev")


# ------------------------------------------------------------
# TAB 2: OCCUPANCY
# ------------------------------------------------------------
with tab_occ:
    with st.container(border=True):
        section("🔥 Zone-wise Hourly Occupancy Heatmap", "Darker = more crowded. Hover for exact values.")
        pivot = f.pivot_table(index="zone_name", columns="hour", values="occupancy_percentage", aggfunc="mean")
        fig = px.imshow(pivot, aspect="auto", color_continuous_scale="Turbo",
                        labels=dict(x="Hour of day", y="Zone", color="Occupancy %"))
        fig.update_traces(hovertemplate="<b>%{y}</b> @ %{x}:00<br>%{z:.1f}% occupied<extra></extra>")
        fig.update_xaxes(dtick=1)
        st.plotly_chart(style(fig, 150 + 55 * len(pivot)), use_container_width=True, key="occ_heat")

    c1, c2 = st.columns(2)

    with c1:
        with st.container(border=True):
            section("🕒 Hourly Occupancy Profile", "Average occupancy by hour, split by zone")
            hz = f.groupby(["hour", "zone_name"])["occupancy_percentage"].mean().reset_index()
            fig = px.line(hz, x="hour", y="occupancy_percentage", color="zone_name", markers=True,
                          line_shape="spline", color_discrete_sequence=COLORWAY)
            fig.update_traces(hovertemplate="<b>%{fullData.name}</b><br>%{x}:00 → %{y:.1f}%<extra></extra>")
            fig.update_xaxes(title="Hour of day", dtick=1)
            fig.update_yaxes(title="Occupancy (%)")
            st.plotly_chart(style(fig, 400), use_container_width=True, key="occ_profile")

    with c2:
        with st.container(border=True):
            section("📊 Occupancy Distribution", "How often is each occupancy level observed?")
            fig = px.histogram(f, x="occupancy_percentage", nbins=30, marginal="box",
                               color_discrete_sequence=["#00C2A8"])
            fig.update_xaxes(title="Occupancy (%)")
            fig.update_yaxes(title="Records")
            st.plotly_chart(style(fig, 400), use_container_width=True, key="occ_dist")


# ------------------------------------------------------------
# TAB 3: REVENUE & PRICING
# ------------------------------------------------------------
with tab_rev:
    c1, c2 = st.columns(2)

    with c1:
        with st.container(border=True):
            section("💰 Facility-wise Revenue", "Top facilities by estimated revenue")
            # Number of available facilities
            total_facilities = f["facility_id"].nunique()

            if total_facilities > 3:

                top_n = st.slider(
                    "Show top N facilities",
                    min_value=3,
                    max_value=total_facilities,
                    value=min(10, total_facilities),
                    key="top_n"
                )

            else:

                top_n = total_facilities

                st.info(
                    f"Only {total_facilities} facilities available "
                    "for the selected filters."
                )


            fr = (
                f.groupby("facility_id")["estimated_revenue_bdt"]
                .sum()
                .nlargest(top_n)
                .sort_values()
                .reset_index()
            )
            fig = px.bar(fr, x="estimated_revenue_bdt", y="facility_id", orientation="h",
                         color="estimated_revenue_bdt", color_continuous_scale=["#4DA8FF", "#6C63FF", "#9B5DE5"],
                         text=fr["estimated_revenue_bdt"].map(fmt_bdt))
            fig.update_traces(textposition="outside", cliponaxis=False,
                              hovertemplate="<b>%{y}</b><br>৳%{x:,.0f}<extra></extra>")
            fig.update_coloraxes(showscale=False)
            fig.update_xaxes(title="Revenue (৳)")
            fig.update_yaxes(title="", type="category")
            st.plotly_chart(style(fig, max(380, 34 * len(fr) + 120)), use_container_width=True, key="rev_fac")

    with c2:
        with st.container(border=True):
            section("💲 Zone-wise Average Hourly Rate", "Average price charged per hour")
            zrate = f.groupby("zone_name")["hourly_rate_bdt"].mean().sort_values(ascending=False).reset_index()
            fig = px.bar(zrate, x="zone_name", y="hourly_rate_bdt", color="hourly_rate_bdt",
                         color_continuous_scale=["#00C2A8", "#4DA8FF", "#6C63FF"],
                         text=zrate["hourly_rate_bdt"].map(lambda v: f"৳{v:.1f}"))
            fig.update_traces(textposition="outside", cliponaxis=False,
                              hovertemplate="<b>%{x}</b><br>৳%{y:.2f} / hour<extra></extra>")
            fig.update_coloraxes(showscale=False)
            fig.update_xaxes(title="")
            fig.update_yaxes(title="Avg rate (৳)")
            st.plotly_chart(style(fig, 440), use_container_width=True, key="rev_rate")

    with st.container(border=True):
        section("📊 Combined: Occupancy × Pricing × Revenue",
                "X = avg occupancy, Y = avg hourly rate, bubble size = total revenue")
        zc = f.groupby("zone_name").agg(
            occupancy=("occupancy_percentage", "mean"),
            rate=("hourly_rate_bdt", "mean"),
            revenue=("estimated_revenue_bdt", "sum"),
        ).reset_index()
        fig = px.scatter(zc, x="occupancy", y="rate", size="revenue", color="zone_name",
                         text="zone_name", size_max=60, color_discrete_sequence=COLORWAY,
                         hover_data={"revenue": ":,.0f", "occupancy": ":.1f", "rate": ":.1f"})
        fig.update_traces(textposition="top center", marker=dict(line=dict(width=1.5, color="white"), opacity=0.85))
        fig.update_xaxes(title="Avg occupancy (%)", showgrid=True, gridcolor="rgba(128,128,128,0.15)")
        fig.update_yaxes(title="Avg hourly rate (৳)")
        fig.update_layout(showlegend=False)
        st.plotly_chart(style(fig, 460), use_container_width=True, key="rev_combined")

    with st.container(border=True):
        section("📅 Daily Revenue Trend", "Estimated revenue per day")
        dr = f.groupby("date")["estimated_revenue_bdt"].sum().reset_index()
        fig = px.area(dr, x="date", y="estimated_revenue_bdt", color_discrete_sequence=["#00C2A8"])
        fig.update_traces(line=dict(width=3, shape="spline"),
                          hovertemplate="%{x|%d %b %Y}<br><b>৳%{y:,.0f}</b><extra></extra>")
        fig.update_yaxes(title="Revenue (৳)")
        fig.update_xaxes(title="")
        st.plotly_chart(style(fig, 360), use_container_width=True, key="rev_daily")


# ------------------------------------------------------------
# TAB 4: MAP
# ------------------------------------------------------------

with tab_map:
    with st.container(border=True):
        section(
            "📍 Parking Facility Map",
            "Bubble size = parking capacity | Colour = occupancy status"
        )

        if LAT_COL and LON_COL:
            # Aggregate data for each parking facility
            m = (
                f.groupby("facility_id")
                .agg(
                    lat=(LAT_COL, "mean"),
                    lon=(LON_COL, "mean"),
                    occupancy=("occupancy_percentage", "mean"),
                    revenue=("estimated_revenue_bdt", "sum"),
                    capacity=("capacity", "first"),
                    zone=("zone_name", "first"),
                    occupancy_status=(
                        "occupancy_status",
                        lambda x: x.mode().iloc[0] if not x.mode().empty else "Unknown"
                    )
                )
                .reset_index()
            )

            # Remove invalid geographical coordinates
            m = m.dropna(subset=["lat", "lon"])
            m = m[
                m["lat"].between(-90, 90)
                & m["lon"].between(-180, 180)
            ]

            if not m.empty:

                # Different colours for occupancy categories
                status_colors = {
                    "Low": "#2ECC71",
                    "Medium": "#F1C40F",
                    "High": "#E67E22",
                    "Full": "#E74C3C",
                    "Unknown": "#95A5A6"
                }

                # Create interactive geographical map
                map_fn = (
                    px.scatter_map
                    if hasattr(px, "scatter_map")
                    else px.scatter_mapbox
                )

                fig = map_fn(
                    m,
                    lat="lat",
                    lon="lon",
                    size="capacity",
                    color="occupancy_status",
                    hover_name="facility_id",
                    hover_data={
                        "zone": True,
                        "occupancy": ":.2f",
                        "occupancy_status": True,
                        "capacity": True,
                        "revenue": ":,.2f",
                        "lat": False,
                        "lon": False
                    },
                    color_discrete_map=status_colors,
                    size_max=35,
                    zoom=10
                )

                # Set map style
                if hasattr(px, "scatter_map"):
                    fig.update_layout(map_style="carto-positron")
                else:
                    fig.update_layout(mapbox_style="carto-positron")

                fig.update_layout(
                    height=600,
                    margin=dict(l=0, r=0, t=30, b=0),
                    legend_title_text="Occupancy Status",
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="left",
                        x=0
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    key="map_main"
                )

                st.caption(
                    "Green = Low | Yellow = Medium | "
                    "Orange = High | Red = Full occupancy"
                )

            else:
                st.warning("No valid geographical coordinates available.")

        elif plot_location_map is not None:
            st.info(
                "No latitude/longitude columns found — "
                "showing the original static map."
            )

            try:
                import matplotlib.pyplot as plt

                fig_mpl = plot_location_map(f, show=False)
                st.pyplot(fig_mpl, use_container_width=True)
                plt.close(fig_mpl)

            except Exception as e:
                st.error(f"Unable to generate map: {e}")

        else:
            st.warning(
                "No latitude/longitude columns found in the dataset, "
                "so the map cannot be drawn."
            )


# ------------------------------------------------------------
# TAB 5: DATA EXPLORER
# ------------------------------------------------------------
with tab_data:
    with st.container(border=True):
        section("🗂️ Filtered Data Explorer", f"{len(f):,} records match your filters")
        st.dataframe(
            f.drop(columns=["date", "hour"], errors="ignore"),
            use_container_width=True,
            hide_index=True,
            height=420,
        )
        st.download_button(
            "⬇️ Download filtered data (CSV)",
            data=f.drop(columns=["date", "hour"], errors="ignore").to_csv(index=False).encode("utf-8"),
            file_name="filtered_parking_data.csv",
            mime="text/csv",
        )

    with st.expander("📐 Summary statistics"):
        st.dataframe(
            f[["occupancy_percentage", "hourly_rate_bdt", "available_bays", "estimated_revenue_bdt"]].describe().T,
            use_container_width=True,
        )


# ============================================================
# 10. FOOTER
# ============================================================

st.divider()
st.markdown(
    """
<div style="text-align:center; opacity:.6; font-size:13px;">
<b>Smart City Parking Occupancy & Pricing Visualizer</b><br>
Built with Python · Pandas · Plotly · Streamlit
</div>
""",
    unsafe_allow_html=True,
)