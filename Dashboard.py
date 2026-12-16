
import streamlit as st
import pandas as pd
import plotly.express as px
import subprocess
import sys
import html
from pathlib import Path
from doctify_api import get_doctors , get_doctor_reviews, get_all_doctor_reviews
import base64
from datetime import date
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import time
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import subprocess






analyzer = SentimentIntensityAnalyzer()


def analyze_sentiment(comment):

    if pd.isna(comment) or not str(comment).strip():
        return "Unknown"

    score = analyzer.polarity_scores(str(comment))["compound"]

    if score >= 0.05:
        return "Positive"

    elif score <= -0.05:
        return "Negative"

    else:
        return "Neutral"


st.set_page_config(
    page_title="PRIME Hospital Doctor Dashboard",
    page_icon="prime_logo.jpeg",
    layout="wide"
)


# -------------------------------
# DOCTOR REVIEW POPUP STATE
# -------------------------------

if "show_reviews" not in st.session_state:
    st.session_state["show_reviews"] = False

if "selected_doctor_id" not in st.session_state:
    st.session_state["selected_doctor_id"] = None

if "review_page" not in st.session_state:
    st.session_state["review_page"] = 0
    
# -------------------------------
# 1. FILE PATH
# -------------------------------

BASE_DIR = Path(__file__).parent

CSV_FILE = BASE_DIR / "doctors_cache.csv"

SCRIPT_FILE = BASE_DIR / "refresh_reviews.py"


# -------------------------------
# 2. LOAD DATA
# -------------------------------

@st.cache_data
# def load_data():

#     #df = pd.read_excel(EXCEL_FILE)

#     df["Rating"] = pd.to_numeric(
#         df["Rating"], errors="coerce"
#     )

#     df["Total Reviews"] = pd.to_numeric(
#         df["Total Reviews"], errors="coerce"
#     ).fillna(0)

#     df["Doctor Name"] = df["Doctor Name"].fillna("Unknown")

#     df["Specialties"] = df["Specialties"].fillna("Not Available")

#     return df

# -------------------------------
# SENTIMENT ANALYSIS
# -------------------------------


    
def show_loading_screen():

    image_path = r"C:\Users\sameer.buhari\Desktop\Currently working\PRIME_UAE_Doctor_Directory\prime_logo.jpeg"

    with open(image_path, "rb") as image_file:
        logo = base64.b64encode(image_file.read()).decode("utf-8")

    loading_html = f"""
    <div style="
        position:fixed;
        inset:0;
        background:white;
        z-index:999999;
        display:flex;
        justify-content:center;
        align-items:center;
        flex-direction:column;">

        <div style="position:relative;width:180px;">

            <img src="data:image/jpeg;base64,{logo}"
                style="width:100%;display:block;">

            <div class="color-wave"></div>
        </div>

        <h3 style="color:#0072BC;margin-top:25px;">
            Loading PRIME Doctor Data...
        </h3>
    </div>

    <style>
    .color-wave {{
        position:absolute;
        left:0;
        bottom:0;
        width:100%;
        height:100%;
        background:linear-gradient(
            to top,
            rgba(255,255,255,0.75),
            rgba(255,255,255,0)
        );
        pointer-events:none;
        animation:wave 2.5s ease-in-out infinite;
    }}

    @keyframes wave {{
        0% {{ transform:translateY(75%); }}
        50% {{ transform:translateY(-75%); }}
        100% {{ transform:translateY(75%); }}
    }}
    </style>
    """

    st.html(loading_html)
    
# -------------------------------
# 2. LOAD DATA
# -------------------------------

DOCTORS_FILE = (
    Path(__file__).resolve().parent / "doctors_cache.csv"
)


@st.cache_data(show_spinner=False)
def load_data(file_path, modified_time):

    return pd.read_csv(file_path)


# Check whether doctor CSV exists
if not DOCTORS_FILE.exists():

    st.error(
        "Doctor data not found. "
        "Please run refresh_reviews.py first."
    )

    st.stop()


loading_placeholder = st.empty()

with loading_placeholder.container():
    show_loading_screen()


# Measure loading time
start_time = time.perf_counter()

df = load_data(
    str(DOCTORS_FILE),
    DOCTORS_FILE.stat().st_mtime
)

end_time = time.perf_counter()

# Convert data types
df["Rating"] = pd.to_numeric(
    df["Rating"], errors="coerce"
)

df["Total Reviews"] = pd.to_numeric(
    df["Total Reviews"], errors="coerce"
).fillna(0)

df["Doctor Name"] = df["Doctor Name"].fillna("Unknown")

df["Specialties"] = df["Specialties"].fillna("Not Available")

#st.write(f"Doctor data loading time: {end_time - start_time:.2f} seconds")

loading_placeholder.empty()


# -------------------------------
# 3. HEADER CARD AND REFRESH
# -------------------------------

with st.container(border=True):

    logo_col, title_col, refresh_col = st.columns(
        [1.2, 5, 1.7],
        vertical_alignment="center"
    )

    # LOGO
    with logo_col:
        st.image("prime_logo.jpeg", width=120)

    # TITLE
    with title_col:

        st.markdown("""
            <div style="
                background: #EAF4F8;
                padding: 14px 18px;
                border-radius: 10px;
                border-left: 5px solid #008C95;
            ">
                <h1 style="
                    color: #16445B;
                    font-size: 30px;
                    font-weight: 750;
                    margin: 0;
                ">
                    PRIME Hospital
                </h1>
                <p style="
                    color: #66818F;
                    font-size: 14px;
                    margin: 5px 0 0 0;
                ">
                    Doctor Performance &amp; Reputation Dashboard
                </p>
            </div>
        """, unsafe_allow_html=True)

    # REFRESH BUTTON
    with refresh_col:

        if st.button("🔄 Refresh", use_container_width=True):

            with st.spinner("Extracting Doctify data..."):

                result = subprocess.run(
                    [sys.executable, str(SCRIPT_FILE)],
                    capture_output=True,
                    text=True,
                    cwd=str(BASE_DIR)
                )

                if result.returncode == 0:
                    st.cache_data.clear()
                    st.success("Data refreshed!")
                    st.rerun()

                else:
                    st.error("Extraction failed")
                    st.code(result.stderr)

st.write("")




# -------------------------------
# 4. SIDEBAR FILTERS
# -------------------------------

# SIDEBAR HEADER
st.sidebar.markdown("""
<div style="
    background: #008C95;
    padding: 11px 14px;
    border-radius: 8px;
    border-left: 5px solid #008C95;
    margin-bottom: 12px;
">
    <div style="
        color: #EAF4F8;
        font-size: 19px;
        font-weight: 700;
    ">
        Dashboard Filters
    </div>
    <div style="
        color: #EAF4F8;
        font-size: 12px;
        margin-top: 3px;
    ">
        Doctor performance overview
    </div>
</div>
""", unsafe_allow_html=True)


# SEARCH DOCTOR
search_name = st.sidebar.text_input(
    "🔎 Search Doctor",
    placeholder="Enter doctor name..."
)


# SPECIALTY
all_specialties = sorted(set(
    specialty.strip()
    for values in df["Specialties"].fillna("")
    for specialty in values.split(",")
    if specialty.strip()
))

selected_specialties = st.sidebar.multiselect(
    "🩺 Specialty",
    all_specialties,
    placeholder="All specialties"
)


# MINIMUM RATING
min_rating = st.sidebar.slider(
    "⭐ Minimum Rating",
    min_value=0.0,
    max_value=5.0,
    value=0.0,
    step=0.1
)


# MINIMUM REVIEWS
min_reviews = st.sidebar.number_input(
    "💬 Minimum Reviews",
    min_value=0,
    value=0,
    step=1
)


# REVIEW DATE RANGE
selected_dates = st.sidebar.date_input(
    "📅 Review Date Range",
    value=(date(2000, 1, 1), date.today()),
    min_value=date(2000, 1, 1),
    max_value=date.today(),
    format="DD/MM/YYYY"
)


# -------------------------------
# 5. APPLY FILTERS
# -------------------------------

filtered = df.copy()

if search_name:

    filtered = filtered[
        filtered["Doctor Name"].str.contains(
            search_name,
            case=False,
            na=False
        )
    ]

if selected_specialties:

    filtered = filtered[
        filtered["Specialties"].apply(
            lambda x: any(
                specialty in x
                for specialty in selected_specialties
            )
        )
    ]

filtered = filtered[
    (filtered["Rating"] >= min_rating) &
    (filtered["Total Reviews"] >= min_reviews)
]
# -------------------------------
# RESET OPEN DOCTOR REVIEWS WHEN FILTERS CHANGE
# -------------------------------

if "selected_top10_review_id" not in st.session_state:
    st.session_state["selected_top10_review_id"] = None

current_filter_signature = (
    search_name,
    tuple(selected_specialties),
    float(min_rating),
    int(min_reviews),
    tuple(selected_dates) if isinstance(selected_dates, (tuple, list))
    else selected_dates,
    tuple(sorted(
        filtered["Doctor ID"].dropna().astype(str).unique()
    ))
)

if "previous_filter_signature" not in st.session_state:

    st.session_state["previous_filter_signature"] = current_filter_signature

elif (
    st.session_state["previous_filter_signature"]
    != current_filter_signature
):

    st.session_state["selected_top10_review_id"] = None

    st.session_state["previous_filter_signature"] = current_filter_signature


# -------------------------------
# LOAD SAVED PATIENT REVIEWS
# -------------------------------

from pathlib import Path

REVIEW_CACHE_DIR = (
    Path(__file__).resolve().parent / "review_cache"
)

review_files = list(
    REVIEW_CACHE_DIR.glob("doctor_*.csv")
) if REVIEW_CACHE_DIR.exists() else []

review_data = []

for file in review_files:

    try:
        review_data.append(pd.read_csv(file))

    except Exception as e:
        print(f"Error reading {file.name}: {e}")


if review_data:

    all_reviews_df = pd.concat(
        review_data,
        ignore_index=True
    )

    filtered_ids = set(
        filtered["Doctor ID"].dropna().astype(str)
    )

    all_reviews_df["Doctor ID"] = (
        all_reviews_df["Doctor ID"].astype(str)
    )

    reviews_df = all_reviews_df[
        all_reviews_df["Doctor ID"].isin(filtered_ids)
    ].copy()

else:

    reviews_df = pd.DataFrame()


# -------------------------------
# 6. OVERALL PERFORMANCE CARDS
# -------------------------------

st.subheader("Overall Performance")

c1, c2, c3, c4, c5, c6 = st.columns(6)

average_rating = filtered["Rating"].mean()
highest_rating = filtered["Rating"].max()
total_reviews = filtered["Total Reviews"].sum()
total_doctors = len(filtered)

positive_comments = 0
negative_comments = 0
if not reviews_df.empty and "Comment" in reviews_df.columns:

    comments = (
        reviews_df["Comment"]
        .dropna()
        .astype(str)
        .str.strip()
    )

    comments = comments[comments != ""]

    if not comments.empty:

        sentiments = comments.apply(analyze_sentiment)

        positive_comments = int(
            (sentiments == "Positive").sum()
        )

        negative_comments = int(
            (sentiments == "Negative").sum()
        )
cards = [
    {
        "title": "Total Doctors",
        "value": f"{total_doctors:,}",
        "subtitle": "Doctors listed",
        "icon": "👨‍⚕️",
        "color": "#E8F1FF",
        "title_color": "#365D91",
        "value_color": "#174A8B"
    },
    {
        "title": "Average Rating",
        "value": f"⭐ {average_rating:.2f}" if pd.notna(average_rating) else "N/A",
        "subtitle": "Overall doctor rating",
        "icon": "📊",
        "color": "#EAF2FF",
        "title_color": "#365D91",
        "value_color": "#174A8B"
    },
    {
        "title": "Total Reviews",
        "value": f"{total_reviews:,.0f}",
        "subtitle": "Patient feedback",
        "icon": "💬",
        "color": "#E5F6EF",
        "title_color": "#347A5B",
        "value_color": "#16734B"
    },
    {
        "title": "Highest Rating",
        "value": f"⭐ {highest_rating:.2f}" if pd.notna(highest_rating) else "N/A",
        "subtitle": "Best doctor rating",
        "icon": "🏆",
        "color": "#F2EAFE",
        "title_color": "#7553A6",
        "value_color": "#6635A5"
    },
    {
        "title": "Positive Comments",
        "value": f"{positive_comments:,}",
        "subtitle": "Positive patient feedback",
        "icon": "😊",
        "color": "#E5F6EF",
        "title_color": "#347A5B",
        "value_color": "#16734B"
    },
    {
        "title": "Negative Comments",
        "value": f"{negative_comments:,}",
        "subtitle": "Negative patient feedback",
        "icon": "😞",
        "color": "#FCE8E8",
        "title_color": "#A33A3A",
        "value_color": "#C62828"
    }
]
columns = st.columns(6)

for col, card in zip(columns, cards):

    with col:

        card_html = f"""
        <div style="
            background:{card['color']};
            padding:12px 4px;
            border-radius:14px;
            text-align:center;
            height:130px;
            width:100%;
            box-sizing:border-box;
            overflow:hidden;
            border:1px solid #DCE5F0;
            box-shadow:0 2px 7px rgba(0,0,0,0.05);
        ">

            <div style="font-size:20px;">
                {card['icon']}
            </div>

            <div style="
                font-size:11px;
                color:{card['title_color']};
                font-weight:600;
                margin-top:4px;
                white-space:nowrap;
            ">
                {card['title']}
            </div>

            <div style="
                font-size:23px;
                font-weight:bold;
                color:{card['value_color']};
                margin-top:5px;
            ">
                {card['value']}
            </div>

            <div style="
                font-size:9px;
                color:{card['title_color']};
                margin-top:3px;
                white-space:nowrap;
            ">
                {card['subtitle']}
            </div>

        </div>
        """

        st.html(card_html)

st.divider()

# -------------------------------
# TOP 10 DOCTOR CARDS
# -------------------------------

st.subheader("🏆 Top 10 Doctors")


# -------------------------------
# BAYESIAN RANKING
# -------------------------------

top10 = filtered.copy()

numeric_columns = [
    "Rating",
    "Total Reviews",
    "Overall Experience",
    "Bedside Manner",
    "Explanation"
]

for col in numeric_columns:
    top10[col] = pd.to_numeric(top10[col], errors="coerce")

top10 = top10.dropna(subset=["Rating", "Total Reviews"])

# Minimum 10 reviews
top10 = top10[top10["Total Reviews"] >= 10]

# Overall average rating
C = pd.to_numeric(
    filtered["Rating"], errors="coerce"
).mean()

# Prior strength
m = 10

# Bayesian adjusted rating
top10["Adjusted Rating"] = (
    (top10["Total Reviews"] / (top10["Total Reviews"] + m))
    * top10["Rating"]
    +
    (m / (top10["Total Reviews"] + m))
    * C
)

# Get top 10 doctors
top10 = (
    top10.sort_values(
        by=["Adjusted Rating", "Total Reviews"],
        ascending=[False, False]
    )
    .head(10)
    .reset_index(drop=True)
)

# -------------------------------
# CARD COLORS
# -------------------------------

card_colors = [
    "#E8F1FF", "#E5F6EF", "#FFF4DD", "#F2EAFE", "#FCE8E8",
    "#E5F5F7", "#FCEEF5", "#EDF0FF", "#F1F5E8", "#FFF0E5"
]

# -------------------------------
# DISPLAY 10 DOCTORS IN 2 ROWS
# -------------------------------

for row in range(2):

    columns = st.columns(5)

    for col_index in range(5):

        index = row * 5 + col_index

        if index >= len(top10):
            break

        doctor = top10.iloc[index]
        card_color = card_colors[index]
        with columns[col_index]:

            # -------------------------------
            # DOCTOR IMAGE
            # -------------------------------

            image_url = doctor.get("Profile Image")

            if (
                pd.notna(image_url)
                and str(image_url).startswith("https://")
            ):
                image_html = f"""
                <img src="{html.escape(str(image_url), quote=True)}"
                     style="width:75px;height:75px;
                     object-fit:cover;border-radius:50%;
                     border:3px solid white;">
                """
            else:
                image_html = "<div style='font-size:45px;'>👨‍⚕️</div>"

            # -------------------------------
            # DOCTOR METRICS
            # -------------------------------

            metrics_html = ""

            metrics = [
                ("Overall Experience", "🌟"),
                ("Bedside Manner", "🤝"),
                ("Explanation", "💬")
            ]

            for metric, emoji in metrics:

                value = doctor.get(metric)

                if pd.notna(value):
                    display_value = f"{float(value):.2f} / 5"
                else:
                    display_value = "N/A"

                metrics_html += f"""
                <div style="
                    display:flex;
                    justify-content:space-between;
                    font-size:11px;
                    padding:6px 2px;
                    color:#263445;
                    border-bottom:1px solid rgba(0,0,0,0.08);">
                    <span>{emoji} {metric}</span>
                    <b>{display_value}</b>
                </div>
                """

            # -------------------------------
            # REVIEW COUNT
            # -------------------------------

            review_count = doctor.get("Total Reviews")

            if pd.notna(review_count):
                review_count = int(review_count)
            else:
                review_count = 0

            # -------------------------------
            # COMPLETE DOCTOR CARD
            # -------------------------------

            card_html = f"""
            <div style="
                background-color:{card_color};
                border:1px solid #CBD5E1;
                border-radius:14px;
                padding:15px 10px;
                text-align:center;
                min-height:270px;
                box-shadow:0 2px 6px rgba(0,0,0,0.08);
            ">

                <div style="margin-bottom:10px;">
                    {image_html}
                </div>

                <div style="
                    font-size:13px;
                    font-weight:bold;
                    min-height:35px;
                    color:#263445;">
                    {html.escape(str(doctor['Doctor Name']))}
                </div>

                <div style="
                    font-size:18px;
                    font-weight:bold;
                    color:#B77900;">
                    ⭐ {float(doctor['Adjusted Rating']):.2f} / 5
                </div>

                <div style="font-size:10px;color:#555;">
                    Adjusted Rating
                </div>

                <div style="
                    font-size:12px;
                    color:#555;
                    margin-bottom:10px;">
                    📝 {review_count} Reviews
                </div>

                {metrics_html}

            </div>
            """

            # IMPORTANT: Use st.html(), not st.markdown()
            st.html(card_html)
            
            # -------------------------------
            # VIEW REVIEWS - TOP 10
            # -------------------------------

            if st.button(
                "📝 View Reviews",
                key=f"top10_review_{doctor['Doctor ID']}",
                use_container_width=True
            ):

                st.session_state["selected_doctor_id"] = str(
                    doctor["Doctor ID"]
                )

                st.session_state["show_reviews"] = True
                st.session_state["review_page"] = 0
                
    
# -------------------------------
# 9. SPECIALTY ANALYSIS
# -------------------------------

st.divider()

st.subheader("Specialty Analysis")

specialty_data = (
    filtered.assign(
        Specialty=filtered["Specialties"].str.split(",")
    )
    .explode("Specialty")
)

specialty_data["Specialty"] = (
    specialty_data["Specialty"].str.strip()
)

specialty_data = specialty_data[
    specialty_data["Specialty"].notna() &
    (specialty_data["Specialty"] != "") &
    (specialty_data["Specialty"] != "Not Available")
]

specialty_count = (
    specialty_data.groupby("Specialty")
    .size()
    .reset_index(name="Doctors")
    .sort_values("Doctors", ascending=False)
)

if not specialty_count.empty:

    col1, col2 = st.columns([1, 1.5])

    # DONUT CHART
    with col1:

        fig = px.pie(
            specialty_count.head(8),
            names="Specialty",
            values="Doctors",
            hole=0.55,
            title="Specialty Share",
            color_discrete_sequence=px.colors.qualitative.Set2
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Doctors: %{value}<br>"
                "Share: %{percent}<extra></extra>"
            )
        )

        fig.update_layout(
            height=380,
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.15,
                xanchor="center",
                x=0.5
            ),
            margin=dict(t=55, b=80, l=10, r=10)
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # HORIZONTAL BAR CHART
    with col2:

        top_specialties = specialty_count.head(10).sort_values(
            "Doctors",
            ascending=True
        )

        fig = px.bar(
            top_specialties,
            x="Doctors",
            y="Specialty",
            orientation="h",
            text="Doctors",
            title="Top 10 Specialties by Doctor Count",
            color="Doctors",
            color_continuous_scale="Blues"
        )

        fig.update_traces(
            textposition="outside",
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Doctors: %{x}<extra></extra>"
            )
        )

        fig.update_layout(
            height=380,
            showlegend=False,
            coloraxis_showscale=False,
            xaxis_title="Number of Doctors",
            yaxis_title="",
            margin=dict(t=55, b=35, l=10, r=35)
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # SPECIALTY SUMMARY TABLE

    st.subheader("Specialty Summary")

    summary = specialty_count.copy()

    summary["Share (%)"] = (
        summary["Doctors"] /
        summary["Doctors"].sum() * 100
    ).round(1)

    summary = summary.rename(
        columns={"Specialty": "Specialty"}
    )

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No specialty data available.")

# -------------------------------
# 10. RATING DISTRIBUTION
# -------------------------------

st.subheader("Rating Distribution")

rating_data = filtered.dropna(subset=["Rating"])

if not rating_data.empty:

    fig = px.histogram(
        rating_data,
        x="Rating",
        nbins=10,
        title="Doctor Rating Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# -------------------------------
# 12. DOCTOR DIRECTORY
# -------------------------------

# -------------------------------
# DOCTOR DIRECTORY
# -------------------------------

st.subheader("👨‍⚕️ Doctor Directory")

display_columns = [
    "Doctor Name",
    "Specialties",
    "Rating",
    "Total Reviews",
    "Overall Experience",
    "Bedside Manner",
    "Explanation"
]

directory = filtered[display_columns].copy()

directory = directory.sort_values(
    "Rating",
    ascending=False
)

st.dataframe(
    directory,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Rating": st.column_config.NumberColumn(
            "Overall Rating",
            format="%.2f ⭐"
        ),
        "Total Reviews": st.column_config.NumberColumn(
            "Total Reviews",
            format="%d"
        ),
        "Overall Experience": st.column_config.NumberColumn(
            "Overall Experience",
            format="%.2f"
        ),
        "Bedside Manner": st.column_config.NumberColumn(
            "Bedside Manner",
            format="%.2f"
        ),
        "Explanation": st.column_config.NumberColumn(
            "Explanation",
            format="%.2f"
        )
    }
)

st.divider()





# -------------------------------
# 13. INDIVIDUAL DOCTOR PROFILE
# -------------------------------

st.subheader("👨‍⚕️ Doctor Profile")

if not filtered.empty:

    doctor_options = sorted(
        filtered["Doctor Name"]
        .dropna()
        .unique()
        .tolist()
    )

    if doctor_options:

        # Doctor selection
        selected_doctor = st.selectbox(
            "Select Doctor",
            doctor_options,
            key="profile_doctor"
        )

        doctor = filtered[
            filtered["Doctor Name"] == selected_doctor
        ].iloc[0]

        # -------------------------------
        # PROFILE CARD
        # -------------------------------

        with st.container(border=True):

            image_col, details_col = st.columns([1, 3])

            with image_col:

                image_url = doctor.get("Profile Image")

                if pd.notna(image_url) and str(image_url).strip():

                    st.image(
                        image_url,
                        width=170
                    )

                else:

                    st.markdown(
                        "<div style='font-size:90px;text-align:center;'>"
                        "👨‍⚕️</div>",
                        unsafe_allow_html=True
                    )

            with details_col:

                st.markdown(
                    f"## {doctor['Doctor Name']}"
                )

                st.markdown(
                    f"**Specialty:** {doctor['Specialties']}"
                )

                st.caption("PRIME Hospital | Doctify Doctor Profile")

                # Main performance metrics
                metric1, metric2, metric3 = st.columns(3)

                rating = pd.to_numeric(
                    doctor.get("Rating"),
                    errors="coerce"
                )

                total_reviews = pd.to_numeric(
                    doctor.get("Total Reviews"),
                    errors="coerce"
                )

                metric1.metric(
                    "⭐ Overall Rating",
                    f"{rating:.2f} / 5"
                    if pd.notna(rating) else "N/A"
                )

                metric2.metric(
                    "📝 Total Reviews",
                    f"{int(total_reviews):,}"
                    if pd.notna(total_reviews) else "0"
                )

                metric3.metric(
                    "👨‍⚕️ Doctor ID",
                    str(doctor.get("Doctor ID", "N/A"))
                )

        # -------------------------------
        # PERFORMANCE OVERVIEW
        # -------------------------------

        st.markdown("### 📊 Performance Overview")

        def get_profile_score(column):

            score = pd.to_numeric(
                doctor.get(column),
                errors="coerce"
            )

            if pd.isna(score):
                return "N/A", 0.0

            score = float(score)

            progress_value = min(
                max(score / 5, 0),
                1
            )

            return f"{score:.2f} / 5", progress_value

        with st.container(border=True):

            p1, p2, p3 = st.columns(3)

            performance_metrics = [
                ("Overall Experience", "Overall Experience"),
                ("Bedside Manner", "Bedside Manner"),
                ("Explanation", "Explanation")
            ]

            for col, (label, column) in zip(
                [p1, p2, p3],
                performance_metrics
            ):

                score_text, progress_value = get_profile_score(
                    column
                )

                with col:

                    st.markdown(f"**{label}**")

                    st.markdown(
                        f"<h2 style='margin:0;color:#0072BC;'>"
                        f"{score_text}</h2>",
                        unsafe_allow_html=True
                    )

                    st.progress(progress_value)

            st.caption("Performance scores are displayed on a scale of 0 to 5.")

        st.divider()

    else:

        st.info("No doctor names available.")

else:

    st.info("No doctors available. Please adjust your filters.")


# -------------------------------
# VIEW PATIENT REVIEWS BUTTON
# -------------------------------

if st.button(
    "📝 View Patient Reviews",
    key="profile_reviews",
    use_container_width=True
):

    st.session_state["selected_doctor_id"] = str(
        doctor["Doctor ID"]
    ).strip()

    st.session_state["show_reviews"] = True

    st.session_state["review_page"] = 0
    # -------------------------------


# -------------------------------
# COMMON DOCTOR REVIEW POPUP
# -------------------------------

@st.dialog("Doctor Reviews", width="large")
def show_doctor_reviews():

    doctor_id = str(
        st.session_state["selected_doctor_id"]
    ).strip()

    # -------------------------------
    # DOCTOR INFORMATION
    # -------------------------------

    selected = df[
        df["Doctor ID"].astype(str)
        .str.replace(r"\.0$", "", regex=True)
        .str.strip() == doctor_id
    ]

    if selected.empty:
        st.error("Doctor not found.")
        return

    doctor_info = selected.iloc[0]

    st.subheader(doctor_info["Doctor Name"])

    st.write(f"⭐ Overall Rating: {doctor_info['Rating']}")

    # -------------------------------
    # FILTER SELECTED DOCTOR REVIEWS
    # -------------------------------

    if reviews_df.empty:
        st.warning("No patient reviews available.")
        return

    doctor_reviews = reviews_df.copy()

    if "Doctor ID" in doctor_reviews.columns:

        doctor_reviews["Doctor ID"] = (
            doctor_reviews["Doctor ID"]
            .astype(str)
            .str.replace(r"\.0$", "", regex=True)
            .str.strip()
        )

        doctor_reviews = doctor_reviews[
            doctor_reviews["Doctor ID"] == doctor_id
        ]

    else:

        doctor_reviews = doctor_reviews[
            doctor_reviews["Doctor Name"].astype(str).str.strip().str.casefold()
            == str(doctor_info["Doctor Name"]).strip().casefold()
        ]

    if doctor_reviews.empty:
        st.warning("No reviews found for this doctor.")
        return

    # -------------------------------
    # SENTIMENT ANALYSIS
    # -------------------------------

    sentiment_reviews = doctor_reviews[
        doctor_reviews["Comment"].notna()
        & doctor_reviews["Comment"].astype(str).str.strip().ne("")
    ].copy()

    if not sentiment_reviews.empty:

        sentiment_reviews["Sentiment"] = (
            sentiment_reviews["Comment"].apply(analyze_sentiment)
        )

        total_comments = len(sentiment_reviews)

        positive_count = (
            sentiment_reviews["Sentiment"] == "Positive"
        ).sum()

        negative_count = (
            sentiment_reviews["Sentiment"] == "Negative"
        ).sum()

        positive_percentage = positive_count / total_comments * 100
        negative_percentage = negative_count / total_comments * 100

        st.markdown("### 📊 Patient Sentiment Analysis")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "😊 Positive Reviews",
                f"{positive_percentage:.1f}%",
                delta=f"{positive_count} comments"
            )

            st.progress(positive_percentage / 100)

        with col2:

            st.metric(
                "😞 Negative Reviews",
                f"{negative_percentage:.1f}%",
                delta=f"{negative_count} comments"
            )

            st.progress(negative_percentage / 100)

        st.caption(
            f"Based on {total_comments:,} written patient comments."
        )

    
# --------------------------------
# MONTHLY AND YEARLY SENTIMENT CHARTS
# --------------------------------

    st.markdown("### 📈 Patient Sentiment Trends")

    if not sentiment_reviews.empty:

        trend_data = sentiment_reviews.copy()

        trend_data["Review Date"] = pd.to_datetime(
            trend_data["Review Date"],
            errors="coerce",
            utc=True
        ).dt.tz_convert(None)

        trend_data = trend_data.dropna(
            subset=["Review Date"]
        )

        if not trend_data.empty:

            trend_type = st.radio(
                "Trend Period",
                ["Monthly", "Yearly"],
                horizontal=True,
                key="doctor_review_trend"
            )

            if trend_type == "Monthly":

                trend_data["Period"] = (
                    trend_data["Review Date"].dt.strftime("%Y-%m")
                )

            else:

                trend_data["Period"] = (
                    trend_data["Review Date"].dt.strftime("%Y")
                )

            sentiment_trend = pd.crosstab(
                trend_data["Period"],
                trend_data["Sentiment"]
            )

            sentiment_trend = sentiment_trend.reindex(
                columns=["Positive", "Neutral", "Negative"],
                fill_value=0
            )

            st.line_chart(
                sentiment_trend,
                use_container_width=True
            )

        else:

            st.info("No valid review dates available.")

    else:

        st.info("No written comments available.")


    # -------------------------------
    # SORT REVIEWS
    # -------------------------------

    doctor_reviews["Review Date"] = pd.to_datetime(
        doctor_reviews["Review Date"],
        errors="coerce",
        utc=True
    ).dt.tz_convert(None)

    doctor_reviews = doctor_reviews.sort_values(
        "Review Date",
        ascending=False
    ).reset_index(drop=True)

    # -------------------------------
    # PAGINATION
    # -------------------------------

    limit = 10

    total_reviews = len(doctor_reviews)

    total_pages = max(
        1,
        (total_reviews + limit - 1) // limit
    )

    page = st.session_state.get("review_page", 0)

    page = min(max(page, 0), total_pages - 1)

    offset = page * limit

    st.divider()

    st.markdown("### 📝 Patient Comments")

    st.caption(f"Total Reviews: {total_reviews}")

    for _, review in doctor_reviews.iloc[
        offset:offset + limit
    ].iterrows():

        with st.container(border=True):

            rating = pd.to_numeric(
                review.get("Rating"),
                errors="coerce"
            )

            if pd.notna(rating):
                st.write(f"⭐ **{rating:.1f} / 5**")

            comment = review.get("Comment", "")

            if pd.isna(comment) or not str(comment).strip():
                st.write("No written comment.")
            else:
                st.write(str(comment))

            review_date = review["Review Date"]

            if pd.notna(review_date):
                st.caption(
                    review_date.strftime("%d %b %Y")
                )

    # -------------------------------
    # PREVIOUS / NEXT
    # -------------------------------

    st.divider()

    c1, c2, c3 = st.columns([1, 2, 1])

    with c1:

        if st.button(
            "⬅ Previous",
            disabled=page == 0,
            key="review_previous"
        ):

            st.session_state["review_page"] = page - 1
            st.rerun()

    with c2:

        st.write(f"Page {page + 1} of {total_pages}")

    with c3:

        if st.button(
            "Next ➡",
            disabled=page >= total_pages - 1,
            key="review_next"
        ):

            st.session_state["review_page"] = page + 1
            st.rerun()


# -------------------------------
# OPEN COMMON POPUP
# -------------------------------

if (
    st.session_state.get("show_reviews", False)
    and st.session_state.get("selected_doctor_id") is not None
):

    show_doctor_reviews()
