from pathlib import Path
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from filters import apply_filters
from charts import make_chart

st.set_page_config(
    page_title="Global Employment & Unemployment Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sidebar mein Theme Toggle button (Default: Dark)
theme_choice = st.sidebar.radio(
    "🎨 Choose Theme",
    ["Dark", "Light"],
    index=0,
    horizontal=True
)

# Force equal alignment and clean sizing for all chart images in columns
st.markdown(
    """
    <style>
    div[data-testid="stPyplot"] img {
        width: 100%;
        height: auto;
        object-fit: contain;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Agar user Light select kare to Light CSS apply hogi
if theme_choice == "Light":
    st.markdown(
        """
        <style>
        .stApp, [data-testid="stHeader"] {
            background-color: #FFFFFF !important;
            color: #000000 !important;
        }
        [data-testid="stSidebar"] {
            background-color: #F0F2F6 !important;
            color: #000000 !important;
        }
        h1, h2, h3, h4, h5, h6, p, label, span, .stMarkdown, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
            color: #000000 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

DATA_PATH = Path("data/world_bank_employment_indicators.csv")

st.title("📊 Global Employment & Unemployment Dashboard")
st.caption("Explore employment indicators across countries and years using World Bank open data.")

if not DATA_PATH.exists():
    st.warning("Dataset file not found. First run:  python download_data.py")
    st.code("pip install -r requirements.txt\npython download_data.py\nstreamlit run app.py", language="bash")
    st.stop()


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = ["country", "iso3", "year", "region", "income_group", "unemployment_rate"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing)}")

    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    for col in df.columns:
        if col not in ["country", "iso3", "region", "income_group"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["year"])
    df["year"] = df["year"].astype(int)
    df = df.drop_duplicates(subset=["iso3", "year"])

    for cat_col in ["region", "income_group", "country"]:
        df[cat_col] = (
            df[cat_col]
            .replace(["", " ", "nan", "None", "null"], pd.NA)
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )
    return df


try:
    df = load_data(DATA_PATH)
except ValueError as e:
    st.error(str(e))
    st.stop()

regions = sorted(df["region"].unique().tolist())
incomes = sorted(df["income_group"].unique().tolist())
countries = sorted(df["country"].unique().tolist())

year_min, year_max = int(df["year"].min()), int(df["year"].max())
valid_u = df["unemployment_rate"].dropna()
has_u = len(valid_u) > 0
u_min = float(round(valid_u.min(), 1)) if has_u else 0.0
u_max = float(round(valid_u.max(), 1)) if has_u else 100.0

if "region_filter" not in st.session_state:
    st.session_state["region_filter"] = []
if "income_filter" not in st.session_state:
    st.session_state["income_filter"] = []
if "country_filter" not in st.session_state:
    st.session_state["country_filter"] = []
if "year_filter" not in st.session_state:
    st.session_state["year_filter"] = (year_min, year_max)
if "unemp_filter" not in st.session_state:
    st.session_state["unemp_filter"] = (u_min, u_max)
if "keyword_filter" not in st.session_state:
    st.session_state["keyword_filter"] = ""


def reset_filters():
    st.session_state["region_filter"] = []
    st.session_state["income_filter"] = []
    st.session_state["country_filter"] = []
    st.session_state["year_filter"] = (year_min, year_max)
    st.session_state["unemp_filter"] = (u_min, u_max)
    st.session_state["keyword_filter"] = ""


st.sidebar.header("Dashboard Filters")
selected_regions = st.sidebar.multiselect("Region", options=regions, key="region_filter")
selected_incomes = st.sidebar.multiselect("Income Group", options=incomes, key="income_filter")
selected_countries = st.sidebar.multiselect("Countries", options=countries, key="country_filter")
year_range = st.sidebar.slider("Year Range", year_min, year_max, key="year_filter")

if has_u:
    unemployment_range = st.sidebar.slider(
        "Unemployment Rate (%)",
        min_value=u_min,
        max_value=u_max,
        step=0.1,
        key="unemp_filter"
    )
else:
    unemployment_range = None

keyword = st.sidebar.text_input("Search country", key="keyword_filter")
st.sidebar.button("↺ Reset Filters", on_click=reset_filters, use_container_width=True)

if regions == ["Unknown"] or incomes == ["Unknown"]:
    st.sidebar.warning(
        "Note: Your CSV file has missing values in Region or Income Group. "
        "Re-run python download_data.py to fetch real World Bank metadata."
    )

filtered = apply_filters(
    df,
    regions=selected_regions,
    income_groups=selected_incomes,
    countries=selected_countries,
    year_range=year_range,
    unemployment_range=unemployment_range,
    keyword=keyword
)

st.subheader("Key Performance Indicators")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Records", f"{len(filtered):,}")
k2.metric("Countries", f"{filtered['country'].nunique():,}")
k3.metric(
    "Average Unemployment",
    f"{filtered['unemployment_rate'].mean():.2f}%" if filtered["unemployment_rate"].notna().any() else "N/A"
)
k4.metric(
    "Highest Unemployment",
    f"{filtered['unemployment_rate'].max():.2f}%" if filtered["unemployment_rate"].notna().any() else "N/A"
)

if filtered.empty:
    st.info("No records match the selected filters. Change or reset your filters.")
    st.stop()

st.caption(f"Showing {len(filtered):,} filtered country-year records.")
st.subheader("Visual Analysis")

chart_names = [
    "Pie Chart", "Histogram",
    "Line Chart", "Bar Chart",
    "Scatter Plot", "Box Plot",
    "Heatmap", "Area Chart",
    "Count Plot", "Violin Plot"
]

for i in range(0, len(chart_names), 2):
    left, right = st.columns(2)
    for col, chart_name in zip([left, right], chart_names[i:i+2]):
        with col:
            st.markdown(f"**{chart_name}**")
            fig = make_chart(chart_name, filtered)
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)

with st.expander("View filtered data"):
    st.dataframe(filtered, use_container_width=True)
    st.download_button(
        "Download filtered CSV",
        filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_employment_data.csv",
        mime="text/csv"
    )

st.markdown("---")
st.caption("Source: World Bank, World Development Indicators. See README.md for indicator codes, source links and license.")
