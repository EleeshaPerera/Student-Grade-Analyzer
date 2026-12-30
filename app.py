
import sqlite3

import pandas as pd
import streamlit as st
import plotly.express as px
from src.performance_page import render_performance_analysis

from src.config import DATABASE_FILE
from src.student_management import render_student_management
from src.trend_analysis import render_trend_analysis

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Student Grade Analyzer",
    page_icon=":material/school:",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==================================================
# 2. PROFESSIONAL UI DESIGN
# ==================================================

st.markdown("""
<style>
:root {
    --navy: #172554;
    --navy-deep: #111C3A;
    --indigo: #4F46E5;
    --indigo-soft: #EEF2FF;
    --surface: #FFFFFF;
    --canvas: #F5F7FC;
    --text: #1E293B;
    --muted: #64748B;
    --border: #E2E8F0;
}
.stApp { background: var(--canvas); color: var(--text); }
[data-testid="stHeader"] { background: rgba(245,247,252,.92); }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1500px; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111C3A 0%, #202F63 58%, #312E81 100%);
    border-right: 1px solid rgba(255,255,255,.08);
}
[data-testid="stSidebar"] * { color: #F8FAFC; }
[data-testid="stSidebar"] [data-testid="stRadio"] {
    background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.10);
    padding: 12px; border-radius: 14px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 9px; padding: 7px 9px; font-weight: 550;
}
h1 { color: var(--navy) !important; font-weight: 800 !important; letter-spacing: -.035em; }
h2, h3, h4 { color: #263568 !important; font-weight: 700 !important; letter-spacing: -.015em; }
p, [data-testid="stCaptionContainer"] { color: var(--muted); }
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #FFFFFF 0%, #F9FAFF 100%);
    border: 1px solid var(--border); border-top: 3px solid #6366F1;
    padding: 19px 20px; border-radius: 15px;
    box-shadow: 0 5px 18px rgba(23,37,84,.055);
    transition: transform .18s ease, box-shadow .18s ease;
}
[data-testid="stMetric"]:hover { transform: translateY(-2px); box-shadow: 0 9px 24px rgba(23,37,84,.09); }
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-weight: 650; }
[data-testid="stMetricValue"] { color: var(--navy) !important; font-weight: 800; }
[data-testid="stMetricDelta"] { font-weight: 650; }
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(110deg, #4338CA 0%, #6366F1 100%);
    color: #FFFFFF !important; border: 1px solid #6366F1; border-radius: 10px;
    padding: .55rem 1.05rem; font-weight: 650; transition: all .18s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
    background: #3730A3; border-color: #3730A3; transform: translateY(-1px);
}
.stTextInput input, .stNumberInput input, .stDateInput input, .stTextArea textarea,
[data-baseweb="select"] > div {
    background: #FFFFFF !important; color: #1E293B !important;
    border: 1px solid #CBD5E1 !important; border-radius: 9px !important;
}
[data-testid="stTabs"] [data-baseweb="tab-list"] { gap: 8px; border-bottom: 1px solid var(--border); }
[data-testid="stTabs"] [data-baseweb="tab"] { color: #64748B; font-weight: 650; }
[data-testid="stTabs"] [aria-selected="true"] { color: #4338CA !important; border-bottom: 3px solid #4F46E5; }
[data-testid="stDataFrame"], [data-testid="stTable"] {
    background: #FFFFFF; border: 1px solid var(--border); border-radius: 12px; overflow: hidden;
}
[data-testid="stForm"], [data-testid="stExpander"] {
    background: #FFFFFF; border: 1px solid var(--border); border-radius: 14px;
}
[data-testid="stAlert"] { border-radius: 11px; }
hr { border-color: var(--border); }
footer { visibility: hidden; }
#MainMenu { visibility: hidden; }
</style>
""", unsafe_allow_html=True)



# ==================================================
# 3. LOAD STUDENT DATA FROM SQLITE
# ==================================================

def load_student_data():

    connection = sqlite3.connect(str(DATABASE_FILE))

    try:

        students = pd.read_sql_query(
            "SELECT * FROM students",
            connection
        )

        marks = pd.read_sql_query(
            "SELECT * FROM marks",
            connection
        )

        if students.empty or marks.empty:
            return pd.DataFrame()

        data = pd.merge(
            students,
            marks,
            on="student_id",
            how="inner"
        )

        return data

    finally:

        connection.close()


# ==================================================
# 4. ANALYZE STUDENT PERFORMANCE
# ==================================================

def analyze_students(data):

    if data.empty:
        return data

    data = data.copy()

    subject_columns = [
        column
        for column in data.columns
        if column not in ["student_id", "name"]
    ]

    for subject in subject_columns:

        data[subject] = pd.to_numeric(
            data[subject],
            errors="coerce"
        )

    # Calculate total marks

    data["total"] = data[subject_columns].sum(
        axis=1,
        min_count=1
    )

    # Calculate average marks

    data["average"] = data[subject_columns].mean(
        axis=1
    )

    # Calculate grades

    def calculate_grade(average):

        if pd.isna(average):
            return "N/A"

        if average >= 75:
            return "A"

        elif average >= 65:
            return "B"

        elif average >= 50:
            return "C"

        elif average >= 35:
            return "S"

        else:
            return "F"

    data["grade"] = data["average"].apply(
        calculate_grade
    )

    # Calculate Pass / Fail status

    def calculate_status(row):

        if row.isna().any():
            return "Incomplete"

        if (row < 35).any():
            return "Fail"

        return "Pass"

    data["status"] = data[subject_columns].apply(
        calculate_status,
        axis=1
    )

    return data


# ==================================================
# 5. SIDEBAR NAVIGATION
# ==================================================

st.sidebar.markdown("## :material/school: Student Analyzer")
st.sidebar.caption("ACADEMIC PERFORMANCE SYSTEM")

st.sidebar.divider()

_navigation_icons = {
    "Dashboard": "dashboard",
    "Student Management": "groups",
    "Performance Analysis": "analytics",
    "Performance Trends & Early Warning": "monitoring",
}

page = st.sidebar.radio(
    "NAVIGATION",
    list(_navigation_icons.keys()),
    format_func=lambda item: f":material/{_navigation_icons[item]}:  {item}",
)

st.sidebar.divider()

st.sidebar.caption(
    "Student Grade Analyzer v1.0"
)


# ==================================================
# 6. DASHBOARD PAGE
# ==================================================

if page == "Dashboard":

    st.markdown("# :material/school: Student Grade Analyzer")

    st.write(
        "Academic Performance Management Dashboard"
    )

    st.divider()

    st.subheader(":material/space_dashboard: Overview Dashboard")

    try:

        # Load database records

        student_data = load_student_data()

        if student_data.empty:

            st.warning(
                "No student records found. "
                "Please check your SQLite database."
            )

            st.stop()

        # Analyze student data

        results = analyze_students(student_data)

        # Identify subject columns

        subject_columns = [
            column
            for column in results.columns
            if column not in [
                "student_id",
                "name",
                "total",
                "average",
                "grade",
                "status"
            ]
        ]

        # Complete student records only

        valid_results = results.dropna(
            subset=subject_columns
        )

        # ------------------------------------------
        # DASHBOARD STATISTICS
        # ------------------------------------------

        total_students = len(results)

        complete_students = len(valid_results)

        class_average = (
            valid_results["average"].mean()
            if complete_students > 0
            else 0
        )

        passed_students = (
            valid_results["status"] == "Pass"
        ).sum()

        failed_students = (
            valid_results["status"] == "Fail"
        ).sum()

        pass_rate = (
            passed_students / complete_students * 100
            if complete_students > 0
            else 0
        )

        # ------------------------------------------
        # KPI METRIC CARDS
        # ------------------------------------------

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Students",
            total_students
        )

        col2.metric(
            "Class Average",
            f"{class_average:.2f}%"
        )

        col3.metric(
            "Pass Rate",
            f"{pass_rate:.1f}%"
        )

        col4.metric(
            "At-Risk Students",
            int(failed_students)
        )

        st.divider()

        # ==========================================
        # STUDENT PERFORMANCE CHART
        # ==========================================

        st.subheader(":material/leaderboard: Student Performance")

        if not valid_results.empty:

            chart_data = valid_results.sort_values(
                "average",
                ascending=False
            )

            fig = px.bar(
                chart_data,
                x="name",
                y="average",
                color="average",
                color_continuous_scale=[
                    "#C4B5FD",
                    "#6366F1",
                    "#312E81"
                ],
                range_y=[0, 100],
                labels={
                    "name": "Student Name",
                    "average": "Average Marks"
                },
                title="Average Marks by Student"
            )

            fig.update_layout(
                plot_bgcolor="white",
                paper_bgcolor="white",
                font_color="#334155",
                xaxis_title="Student Name",
                yaxis_title="Average Marks",
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "No complete student records available."
            )

        st.divider()

        # ==========================================
        # SUBJECT PERFORMANCE CHART
        # ==========================================

        st.subheader(":material/auto_graph: Subject Performance")

        if not valid_results.empty:

            subject_averages = (
                valid_results[subject_columns]
                .mean()
                .dropna()
            )

            if not subject_averages.empty:

                subject_data = pd.DataFrame({
                    "Subject": subject_averages.index,
                    "Average": subject_averages.values
                })

                fig = px.bar(
                    subject_data,
                    x="Subject",
                    y="Average",
                    color="Subject",
                    color_discrete_sequence=[
                        "#6366F1",
                        "#14B8A6",
                        "#F59E0B",
                        "#EC4899"
                    ],
                    range_y=[0, 100],
                    title="Average Marks by Subject"
                )

                fig.update_layout(
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    showlegend=False,
                    font_color="#334155"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        st.divider()

        # ==========================================
        # GRADE DISTRIBUTION
        # ==========================================

        st.subheader(":material/donut_large: Grade Distribution")

        if not valid_results.empty:

            grade_distribution = (
                valid_results["grade"]
                .value_counts()
                .reindex(
                    ["A", "B", "C", "S", "F"],
                    fill_value=0
                )
                .reset_index()
            )

            grade_distribution.columns = [
                "Grade",
                "Students"
            ]

            grade_distribution = grade_distribution[
                grade_distribution["Students"] > 0
            ]

            if not grade_distribution.empty:

                fig = px.pie(
                    grade_distribution,
                    names="Grade",
                    values="Students",
                    hole=0.55,
                    color="Grade",
                    color_discrete_map={
                        "A": "#14B8A6",
                        "B": "#6366F1",
                        "C": "#F59E0B",
                        "S": "#EC4899",
                        "F": "#EF4444"
                    },
                    title="Student Grade Distribution"
                )

                fig.update_layout(
                    paper_bgcolor="white",
                    font_color="#334155"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

        st.divider()

        # ==========================================
        # STUDENT RECORDS TABLE
        # ==========================================

        st.subheader(":material/table_view: Student Records")

        display_columns = [
            "student_id",
            "name"
        ] + subject_columns + [
            "total",
            "average",
            "grade",
            "status"
        ]

        display_data = results[
            display_columns
        ].copy()

        display_data["average"] = (
            display_data["average"].round(2)
        )

        st.dataframe(
            display_data,
            use_container_width=True,
            hide_index=True
        )

        # Incomplete record notice

        incomplete_students = (
            results["status"] == "Incomplete"
        ).sum()

        if incomplete_students > 0:

            st.warning(
                f"{incomplete_students} student record(s) "
                "have incomplete marks."
            )

    except Exception as error:

        st.error(
            f"Unable to load dashboard: {error}"
        )

        st.info(
            "Please check your database configuration "
            "and table structure."
        )


# ==================================================
# 7. STUDENT MANAGEMENT PAGE
# ==================================================

elif page == "Student Management":

    try:

        render_student_management()

    except Exception as error:

        st.error(
            f"Unable to load Student Management: {error}"
        )
elif page == "Performance Analysis":

    try:
        render_performance_analysis()

    except Exception as error:
        st.error(
            f"Unable to load Performance Analysis: {error}"
        )
elif page == "Performance Trends & Early Warning":

    try:
        render_trend_analysis()

    except Exception as error:
        st.error(
            f"Unable to load Performance Trends: {error}"
        )
# ==================================================
# 8. FOOTER
# ==================================================


st.divider()

st.caption(
    "Student Grade Analyzer | Academic Performance System"
)
