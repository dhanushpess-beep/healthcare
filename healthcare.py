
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
[data-testid="stSidebar"] {
    background: #101827;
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
    st.caption("Advanced Healthcare Analytics and Performance Monitoring")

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


if not CSV_FILE.exists():
    st.error("healthcare_dataset.csv not found!")
    st.info("Place the CSV file in the same folder as healthcare.py.")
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

# ================= SIDEBAR FILTERS =================
st.sidebar.title("🎛️ Dashboard Filters")

if st.sidebar.button("🔄 Reset All Filters"):
    for key in [
        "hospital_filter", "condition_filter",
        "gender_filter", "insurance_filter",
        "admission_filter", "patient_search",
        "date_filter", "age_filter"
    ]:
        st.session_state.pop(key, None)
    st.rerun()

selected_hospital = st.sidebar.multiselect(
    "🏥 Hospital",
    sorted(data["hospital"].dropna().unique()),
    key="hospital_filter"
)

selected_condition = st.sidebar.multiselect(
    "🩺 Medical Condition",
    sorted(data["medical_condition"].dropna().unique()),
    key="condition_filter"
)

selected_gender = st.sidebar.multiselect(
    "👥 Gender",
    sorted(data["gender"].dropna().unique()),
    key="gender_filter"
)

selected_insurance = st.sidebar.multiselect(
    "💳 Insurance Provider",
    sorted(data["insurance_provider"].dropna().unique()),
    key="insurance_filter"
)

selected_admission = st.sidebar.multiselect(
    "🚑 Admission Type",
    sorted(data["admission_type"].dropna().unique()),
    key="admission_filter"
)

# ================= DATE FILTER =================
st.sidebar.subheader("📅 Date Range")

min_date = data["date_of_admission"].min().date()
max_date = data["date_of_admission"].max().date()

date_range = st.sidebar.date_input(
    "Admission Date",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="date_filter"
)

# ================= AGE FILTER =================
st.sidebar.subheader("👤 Age Range")

min_age = int(data["age"].min())
max_age = int(data["age"].max())

if min_age < max_age:
    age_range = st.sidebar.slider(
        "Select Age",
        min_age,
        max_age,
        (min_age, max_age),
        key="age_filter"
    )
else:
    age_range = (min_age, max_age)

# ================= SEARCH =================
search_query = st.sidebar.text_input(
    "🔍 Search Patient / Doctor / Hospital",
    key="patient_search"
)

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
    filtered_data["age"].between(age_range[0], age_range[1])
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

# ================= KPI CALCULATIONS =================
total_patients = len(filtered_data)

acute_admissions = filtered_data[
    filtered_data["admission_type"].astype(str).str.lower().isin(
        ["urgent", "emergency"]
    )
]

emergency_admissions = filtered_data[
    filtered_data["admission_type"].astype(str).str.lower()
    == "emergency"
]

total_billing = filtered_data["billing_amount"].sum()
avg_billing = filtered_data["billing_amount"].mean()
avg_age = filtered_data["age"].mean()
avg_stay = filtered_data["valid_stay"].mean()
total_hospitals = filtered_data["hospital"].nunique()

# ================= KPI DISPLAY =================
st.subheader("📊 Key Performance Indicators")

k1, k2, k3, k4 = st.columns(4)

k1.metric("Total Patients", f"{total_patients:,}")
k2.metric("Acute Admissions", f"{len(acute_admissions):,}")
k3.metric("Total Billing", f"${total_billing:,.2f}")
k4.metric(
    "Average Billing",
    f"${avg_billing:,.2f}" if pd.notna(avg_billing) else "N/A"
)

k5, k6, k7, k8 = st.columns(4)

k5.metric(
    "Average Age",
    f"{avg_age:.1f} Years" if pd.notna(avg_age) else "N/A"
)
k6.metric(
    "Average Stay",
    f"{avg_stay:.1f} Days" if pd.notna(avg_stay) else "N/A"
)
k7.metric("Total Hospitals", f"{total_hospitals:,}")
k8.metric("Emergency Admissions", f"{len(emergency_admissions):,}")

st.markdown("---")

# ================= DASHBOARD TABS =================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Overview",
    "👥 Patient Analytics",
    "🏥 Hospital Analytics",
    "💊 Medical Analytics",
    "📋 Patient Records"
])

# ================= TAB 1: OVERVIEW =================
with tab1:
    st.subheader("📅 Monthly Admission Trends")

    if not filtered_data.empty:
        monthly = filtered_data.copy()
        monthly["Month"] = (
            monthly["date_of_admission"].dt.to_period("M").astype(str)
        )

        monthly = (
            monthly.groupby("Month")
            .size()
            .reset_index(name="Patients")
        )

        fig = px.line(
            monthly,
            x="Month",
            y="Patients",
            markers=True,
            title="Monthly Admissions",
            color_discrete_sequence=["#00C6FF"]
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

        c1, c2 = st.columns(2)

        with c1:
            condition_data = (
                filtered_data["medical_condition"]
                .value_counts()
                .reset_index()
            )
            condition_data.columns = ["Condition", "Patients"]

            fig = px.pie(
                condition_data,
                names="Condition",
                values="Patients",
                hole=0.5,
                title="Medical Conditions Breakdown",
                color_discrete_sequence=COLORS
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with c2:
            admission_data = (
                filtered_data["admission_type"]
                .value_counts()
                .reset_index()
            )
            admission_data.columns = ["Admission Type", "Patients"]

            fig = px.bar(
                admission_data,
                x="Admission Type",
                y="Patients",
                color="Admission Type",
                title="Admission Distribution",
                color_discrete_sequence=COLORS
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )
    else:
        st.info("No records match the current filters.")

# ================= TAB 2: PATIENT ANALYTICS =================
with tab2:
    st.subheader("👥 Patient Demographics")

    if not filtered_data.empty:
        c1, c2 = st.columns(2)

        with c1:
            fig = px.histogram(
                filtered_data,
                x="age",
                nbins=20,
                title="Age Distribution",
                color_discrete_sequence=["#00C6FF"]
            )
            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with c2:
            gender_data = (
                filtered_data["gender"]
                .value_counts()
                .reset_index()
            )
            gender_data.columns = ["Gender", "Patients"]

            fig = px.pie(
                gender_data,
                names="Gender",
                values="Patients",
                hole=0.5,
                title="Gender Distribution",
                color_discrete_sequence=COLORS
            )
            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        blood_data = (
            filtered_data["blood_type"]
            .value_counts()
            .reset_index()
        )
        blood_data.columns = ["Blood Type", "Patients"]

        fig = px.bar(
            blood_data,
            x="Blood Type",
            y="Patients",
            color="Blood Type",
            title="Blood Group Analysis",
            color_discrete_sequence=COLORS
        )
        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )
    else:
        st.info("No patient records available.")

# ================= TAB 3: HOSPITAL ANALYTICS =================
with tab3:
    st.subheader("🏥 Hospital Performance")

    if not filtered_data.empty:
        hospital_stats = (
            filtered_data.groupby("hospital")
            .agg(
                Patients=("name", "count"),
                Total_Billing=("billing_amount", "sum"),
                Average_Billing=("billing_amount", "mean"),
                Average_Stay=("valid_stay", "mean")
            )
            .reset_index()
        )

        c1, c2 = st.columns(2)

        with c1:
            top_hospitals = hospital_stats.nlargest(10, "Patients")

            fig = px.bar(
                top_hospitals,
                x="Patients",
                y="hospital",
                orientation="h",
                title="Top 10 Hospitals by Patients",
                color="Patients",
                color_continuous_scale="Blues"
            )
            fig.update_layout(
                yaxis=dict(autorange="reversed")
            )
            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        with c2:
            top_billing = hospital_stats.nlargest(
                10, "Total_Billing"
            )

            fig = px.bar
            )
