
import streamlit as st
import pandas as pd
import plotly.express as px
import io
from pathlib import Path

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="Healthcare Dashboard",
    page_icon="🏥",
    layout="wide"
)

BASE_DIR = Path(__file__).parent
CSV_FILE = BASE_DIR / "healthcare_dataset.csv"
LOGO_FILE = BASE_DIR / "healthcare.png"

COLORS = [
    "#00C6FF", "#C471F5", "#00F2A9", "#FFD200",
    "#FF416C", "#FF9F43", "#54A0FF", "#5F27CD"
]

# ================= CUSTOM CSS =================
st.markdown("""
<style>
.stApp {
    background-color: #080D19;
    color: white;
}

h1,h2,h3,h4,p,label {
    color: white !important;
}

[data-testid="stMetric"] {
    border-radius: 16px;
    padding: 18px;
    min-height: 110px;
    border: 1px solid rgba(255,255,255,.15);
    box-shadow: 0 8px 25px rgba(0,0,0,.4);
    transition: transform .25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-5px);
}

[data-testid="stHorizontalBlock"] > div:nth-child(1)
[data-testid="stMetric"] {
    background: linear-gradient(135deg,#00C6FF,#0072FF);
}

[data-testid="stHorizontalBlock"] > div:nth-child(2)
[data-testid="stMetric"] {
    background: linear-gradient(135deg,#C471F5,#8E2DE2);
}

[data-testid="stHorizontalBlock"] > div:nth-child(3)
[data-testid="stMetric"] {
    background: linear-gradient(135deg,#00F2A9,#008F5A);
}

[data-testid="stHorizontalBlock"] > div:nth-child(4)
[data-testid="stMetric"] {
    background: linear-gradient(135deg,#FFD200,#F12711);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: white !important;
    font-weight: bold !important;
}

.stDownloadButton button {
    background: linear-gradient(135deg,#2563EB,#7C3AED);
    color: white !important;
    border-radius: 8px;
    border: none;
    font-weight: bold;
}

div[data-baseweb="select"] > div {
    background: #172033;
}

div[data-baseweb="select"] span {
    color: white;
}

div[data-testid="stTextInput"] input {
    background-color: #172033;
    color: white;
}

div[data-testid="stDateInput"] input {
    background-color: #172033;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ================= HEADER =================
col1, col2 = st.columns([1, 8])

with col1:
    if LOGO_FILE.exists():
        st.image(str(LOGO_FILE), width=95)
    else:
        st.markdown("# 🏥")

with col2:
    st.title("Healthcare Performance Dashboard")
    st.caption(
        "Advanced Healthcare Analytics and Performance Monitoring"
    )

st.markdown("---")


# ================= LOAD DATA =================
@st.cache_data
def load_data(file_path, modified_time):
    df = pd.read_csv(file_path)

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )

    return df


@st.cache_data
def clean_data(df):
    df = df.copy()

    required_cols = [
        "name", "age", "gender", "blood_type",
        "medical_condition", "date_of_admission",
        "doctor", "hospital", "insurance_provider",
        "billing_amount", "room_number",
        "admission_type", "discharge_date",
        "medication", "test_results"
    ]

    missing = [c for c in required_cols if c not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df["age"] = pd.to_numeric(df["age"], errors="coerce")

    df["billing_amount"] = pd.to_numeric(
        df["billing_amount"], errors="coerce"
    )

    df["date_of_admission"] = pd.to_datetime(
        df["date_of_admission"], errors="coerce"
    )

    df["discharge_date"] = pd.to_datetime(
        df["discharge_date"], errors="coerce"
    )

    df["length_of_stay"] = (
        df["discharge_date"] - df["date_of_admission"]
    ).dt.days

    df["valid_stay"] = df["length_of_stay"].where(
        df["length_of_stay"] >= 0
    )

    return df.dropna(
        subset=["age", "billing_amount", "date_of_admission"]
    ).reset_index(drop=True)


# ================= CHECK DATASET =================
if not CSV_FILE.exists():
    st.error("healthcare_dataset.csv not found!")
    st.info(
        "Place the CSV file in the same folder as healthcare.py."
    )
    st.stop()

try:
    data = clean_data(
        load_data(str(CSV_FILE), CSV_FILE.stat().st_mtime)
    )

except Exception as e:
    st.error(f"Dataset error: {e}")
    st.stop()

if data.empty:
    st.error("No valid patient records found.")
    st.stop()


# ================= CHART STYLE =================
def style_chart(fig, height=380):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"),
        height=height,
        margin=dict(l=20, r=20, t=50, b=20),
        legend_title_text=""
    )
    return fig


# ================= DASHBOARD FILTERS =================
st.subheader("🎛️ Dashboard Filters")

filter1, filter2, filter3 = st.columns(3)

with filter1:
    selected_hospital = st.multiselect(
        "🏥 Hospital",
        sorted(data["hospital"].dropna().unique()),
        key="hospital_filter"
    )

    selected_condition = st.multiselect(
        "🩺 Medical Condition",
        sorted(data["medical_condition"].dropna().unique()),
        key="condition_filter"
    )

with filter2:
    selected_gender = st.multiselect(
        "👥 Gender",
        sorted(data["gender"].dropna().unique()),
        key="gender_filter"
    )

    selected_insurance = st.multiselect(
        "💳 Insurance Provider",
        sorted(data["insurance_provider"].dropna().unique()),
        key="insurance_filter"
    )

with filter3:
    selected_admission = st.multiselect(
        "🚑 Admission Type",
        sorted(data["admission_type"].dropna().unique()),
        key="admission_filter"
    )

    search_query = st.text_input(
        "🔍 Search Patient / Doctor / Hospital",
        key="patient_search"
    )


# ================= DATE AND AGE FILTERS =================
st.markdown("### 📅 Date and Age Filters")

date_col, age_col, reset_col = st.columns([2, 2, 1])

min_date = data["date_of_admission"].min().date()
max_date = data["date_of_admission"].max().date()

with date_col:
    date_range = st.date_input(
        "Admission Date",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="date_filter"
    )

with age_col:
    min_age = int(data["age"].min())
    max_age = int(data["age"].max())

    if min_age < max_age:
        age_range = st.slider(
            "Select Age Range",
            min_age,
            max_age,
            (min_age, max_age),
            key="age_filter"
        )
    else:
        age_range = (min_age, max_age)

with reset_col:
    st.write("")
    st.write("")

    if st.button(
        "🔄 Reset Filters",
        use_container_width=True
    ):
        for key in [
            "hospital_filter",
            "condition_filter",
            "gender_filter",
            "insurance_filter",
            "admission_filter",
            "patient_search",
            "date_filter",
            "age_filter"
        ]:
            st.session_state.pop(key, None)

        st.rerun()


st.markdown("---")


# ================= APPLY FILTERS =================
filtered_data = data.copy()

if selected_hospital:
    filtered_data = filtered_data[
        filtered_data["hospital"].isin(selected_hospital)
    ]

if selected_condition:
    filtered_data = filtered_data[
        filtered_data["medical_condition"].isin(selected_condition)
    ]

if selected_gender:
    filtered_data = filtered_data[
        filtered_data["gender"].isin(selected_gender)
    ]

if selected_insurance:
    filtered_data = filtered_data[
        filtered_data["insurance_provider"].isin(selected_insurance)
    ]

if selected_admission:
    filtered_data = filtered_data[
        filtered_data["admission_type"].isin(selected_admission)
    ]

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered_data = filtered_data[
        filtered_data["date_of_admission"].dt.date.between(
            start_date, end_date
        )
    ]

filtered_data = filtered_data[
    filtered_data["age"].between(
        age_range[0], age_range[1]
    )
]

if search_query.strip():
    q = search_query.strip()

    mask = (
        filtered_data["name"].astype(str).str.contains(
            q, case=False, na=False
        )
        |
        filtered_data["doctor"].astype(str).str.contains(
            q, case=False, na=False
        )
        |
        filtered_data["hospital"].astype(str).str.contains(
            q, case=False, na=False
        )
    )

    filtered_data = filtered_data[mask]
