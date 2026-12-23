
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Healthcare Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE_DIR = Path(__file__).parent
CSV_FILE = BASE_DIR / "healthcare_dataset.csv"
LOGO_FILE = BASE_DIR / "healthcare.png"

COLORS = [
    "#00C6FF", "#C471F5", "#00F2A9", "#FFD200",
    "#FF416C", "#FF9F43", "#54A0FF", "#5F27CD"
]

# =====================================================
# CUSTOM CSS
# =====================================================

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

div[data-testid="stTextInput"] input,
div[data-testid="stDateInput"] input {
    background-color: #172033;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# HEADER
# =====================================================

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


# =====================================================
# LOAD DATA - OPTIMIZED
# =====================================================

@st.cache_data(show_spinner=False)
def load_data(file_path, modified_time):

    df = pd.read_csv(file_path, low_memory=False)

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )

    return df


@st.cache_data(show_spinner=False)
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

    df["age"] = pd.to_numeric(
        df["age"], errors="coerce"
    )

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
        df["discharge_date"] -
        df["date_of_admission"]
    ).dt.days

    df["valid_stay"] = df["length_of_stay"].where(
        df["length_of_stay"] >= 0
    )

    df = df.dropna(
        subset=[
            "age",
            "billing_amount",
            "date_of_admission"
        ]
    )

    return df.reset_index(drop=True)


# =====================================================
# DATASET CHECK
# =====================================================

if not CSV_FILE.exists():

    st.error("healthcare_dataset.csv not found!")

    st.info(
        "Place healthcare_dataset.csv in the same folder as healthcare.py."
    )

    st.stop()


try:

    raw_data = load_data(
        str(CSV_FILE),
        CSV_FILE.stat().st_mtime
    )

    data = clean_data(raw_data)

except Exception as e:

    st.error(f"Dataset Error: {e}")
    st.stop()


if data.empty:

    st.error("No valid patient records found.")
    st.stop()


# =====================================================
# CHART STYLE
# =====================================================

def style_chart(fig, height=380):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white"),
        height=height,
        margin=dict(
            l=20,
            r=20,
            t=50,
            b=20
        ),
        legend_title_text=""
    )

    return fig


CHART_CONFIG = {
    "displayModeBar": False,
    "responsive": True
}


# =====================================================
# DASHBOARD FILTERS
# =====================================================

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


# =====================================================
# DATE AND AGE FILTERS
# =====================================================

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


# =====================================================
# APPLY FILTERS
# =====================================================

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
            start_date,
            end_date
        )
    ]


filtered_data = filtered_data[
    filtered_data["age"].between(
        age_range[0],
        age_range[1]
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


# =====================================================
# EMPTY DATA CHECK
# =====================================================

if filtered_data.empty:

    st.warning(
        "No patient records found for the selected filters."
    )

    st.stop()


# =====================================================
# KPI CARDS
# =====================================================

st.subheader("📊 Healthcare Performance Overview")

total_patients = len(filtered_data)

average_age = filtered_data["age"].mean()

total_billing = filtered_data["billing_amount"].sum()

average_stay = filtered_data["valid_stay"].mean()

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "👥 Total Patients",
    f"{total_patients:,}"
)

k2.metric(
    "🎂 Average Age",
    f"{average_age:.1f} Years"
)

k3.metric(
    "💰 Total Billing",
    f"${total_billing:,.2f}"
)

k4.metric(
    "🏥 Average Stay",
    f"{average_stay:.1f} Days"
)


# =====================================================
# CHART SECTION
# =====================================================

st.markdown("---")

st.subheader("📈 Healthcare Analytics & Visualizations")


# =====================================================
# 1. BAR CHART - MEDICAL CONDITION
# =====================================================

col1, col2 = st.columns(2)

with col1:

    st.markdown("### 🩺 Patients by Medical Condition")

    condition_data = (
        filtered_data.groupby("medical_condition")
        .size()
        .reset_index(name="patients")
        .sort_values("patients", ascending=False)
    )

    fig1 = px.bar(
        condition_data,
        x="medical_condition",
        y="patients",
        color="medical_condition",
        color_discrete_sequence=COLORS,
        text="patients"
    )

    fig1.update_layout(showlegend=False)

    st.plotly_chart(
        style_chart(fig1),
        use_container_width=True,
        config=CHART_CONFIG
    )


# =====================================================
# 2. LINE CHART - MONTHLY ADMISSIONS
# =====================================================

with col2:

    st.markdown("### 📅 Monthly Patient Admissions")

    monthly_data = filtered_data.copy()

    monthly_data["month"] = (
        monthly_data["date_of_admission"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_data = (
        monthly_data.groupby("month")
        .size()
        .reset_index(name="patients")
        .sort_values("month")
    )

    fig2 = px.line(
        monthly_data,
        x="month",
        y="patients",
        markers=True,
        color_discrete_sequence=["#00C6FF"]
    )

    fig2.update_traces(
        line_width=3,
        marker_size=8
    )

    st.plotly_chart(
        style_chart(fig2),
        use_container_width=True,
        config=CHART_CONFIG
    )


# =====================================================
# 3. PIE CHART - GENDER
# =====================================================

col1, col2 = st.columns(2)

with col1:

    st.markdown("### 👥 Patients by Gender")

    gender_data = (
        filtered_data["gender"]
        .value_counts()
        .rename_axis("gender")
        .reset_index(name="patients")
    )

    fig3 = px.pie(
        gender_data,
        names="gender",
        values="patients",
        color_discrete_sequence=COLORS
    )

    fig3.update_traces(
        textinfo="label+percent"
    )

    st.plotly_chart(
        style_chart(fig3),
        use_container_width=True,
        config=CHART_CONFIG
    )


# =====================================================
# 4. HISTOGRAM - AGE DISTRIBUTION
# =====================================================

with col2:

    st.markdown("### 🎂 Patient Age Distribution")

    fig4 = px.histogram(
        filtered_data,
        x="age",
        nbins=25,
        color_discrete_sequence=["#C471F5"]
    )

    fig4.update_traces(
        marker_line_width=1,
        marker_line_color="white"
    )

    st.plotly_chart(
        style_chart(fig4),
        use_container_width=True,
        config=CHART_CONFIG
    )


# =====================================================
# 5. SCATTER PLOT - AGE VS BILLING
# =====================================================

col1, col2 = st.columns(2)

with col1:

    st.markdown("### 🔵 Age vs Billing Amount")

    scatter_data = filtered_data.sample(
        n=min(3000, len(filtered_data)),
        random_state=42
    )

    fig5 = px.scatter(
        scatter_data,
        x="age",
        y="billing_amount",
        color="gender",
        color_discrete_sequence=COLORS,
        opacity=0.7
    )

    st.plotly_chart(
        style_chart(fig5),
        use_container_width=True,
        config=CHART_CONFIG
    )


# =====================================================
# 6. HEATMAP - CORRELATION
# =====================================================

with col2:

    st.markdown("### 🔥 Numerical Correlation Heatmap")

    numeric_data = filtered_data[
        [
            "age",
            "billing_amount",
            "length_of_stay"
        ]
    ]

    correlation = numeric_data.corr()

    fig6 = px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto"
    )

    st.plotly_chart(
        style_chart(fig6),
        use_container_width=True,
        config=CHART_CONFIG
    )


# =====================================================
# 7. BOX PLOT - BILLING BY ADMISSION TYPE
# =====================================================

col1, col2 = st.columns(2)

with col1:

    st.markdown("### 📦 Billing Amount by Admission Type")

    box_data = filtered_data.sample(
        n=min(5000, len(filtered_data)),
        random_state=42
    )

    fig7 = px.box(
        box_data,
        x="admission_type",
        y="billing_amount",
        color="admission_type",
        color_discrete_sequence=COLORS
    )

    fig7.update_layout(showlegend=False)

    st.plotly_chart(
        style_chart(fig7),
        use_container_width=True,
        config=CHART_CONFIG
    )


# =====================================================
# 8. DONUT CHART - BLOOD GROUP
# =====================================================

with col2:

    st.markdown("### 🩸 Patients by Blood Group")

    blood_data = (
        filtered_data["blood_type"]
        .value_counts()
        .rename_axis("blood_type")
        .reset_index(name="patients")
    )

    fig8 = px.pie(
        blood_data,
        names="blood_type",
        values="patients",
        hole=0.55,
        color_discrete_sequence=COLORS
    )

    fig8.update_traces(
        textinfo="label+percent"
    )

    st.plotly_chart(
        style_chart(fig8),
        use_container_width=True,
        config=CHART_CONFIG
    )


# =====================================================
# 9. BAR CHART - INSURANCE BILLING
# =====================================================

col1, col2 = st.columns(2)

with col1:

    st.markdown("### 💳 Average Billing by Insurance Provider")

    insurance_data = (
        filtered_data.groupby("insurance_provider")[
            "billing_amount"
        ]
        .mean()
        .reset_index()
        .sort_values("billing_amount", ascending=False)
    )

    fig9 = px.bar(
        insurance_data,
        x="insurance_provider",
        y="billing_amount",
        color="insurance_provider",
        color_discrete_sequence=COLORS
    )

    fig9.update_layout(showlegend=False)

    st.plotly_chart(
        style_chart(fig9),
        use_container_width=True,
        config=CHART_CONFIG
    )


# =====================================================
# 10. BAR CHART - LENGTH OF STAY
# =====================================================

with col2:

    st.markdown("### 🏨 Average Hospital Stay by Condition")

    stay_data = (
        filtered_data.dropna(subset=["valid_stay"])
        .groupby("medical_condition")["valid_stay"]
        .mean()
        .reset_index()
        .sort_values("valid_stay", ascending=False)
    )

    fig10 = px.bar(
        stay_data,
        x="medical_condition",
        y="valid_stay",
        color="medical_condition",
        color_discrete_sequence=COLORS
    )

    fig10.update_layout(showlegend=False)

    st.plotly_chart(
        style_chart(fig10),
        use_container_width=True,
        config=CHART_CONFIG
    )


# =====================================================
# PATIENT RECORDS TABLE
# =====================================================

st.markdown("---")

st.subheader("📋 Patient Records")

display_columns = [
    "name",
    "age",
    "gender",
    "medical_condition",
    "hospital",
    "doctor",
    "admission_type",
    "billing_amount",
    "length_of_stay",
    "test_results"
]

st.dataframe(
    filtered_data[display_columns],
    use_container_width=True,
    hide_index=True
)


# =====================================================
# DOWNLOAD REPORT
# =====================================================

st.markdown("---")

st.subheader("📥 Download Healthcare Report")

csv_data = filtered_data.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Patient Data",
    data=csv_data,
    file_name="healthcare_filtered_report.csv",
    mime="text/csv",
    use_container_width=True
)


# =====================================================
# FOOTER
# =====================================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#9CA3AF; padding:15px;">
        🏥 Healthcare Performance Dashboard
        <br>
        Advanced Healthcare Analytics & Data Visualization
    </div>
    """,
    unsafe_allow_html=True
)

