import pandas as pd
import streamlit as st
import plotly.express as px

from src.database import get_all_students
from src.config import SUBJECTS, MIN_MARK, MAX_MARK
from src.assessment_history import (
    create_history_table,
    add_assessment,
    get_student_assessments,
    get_all_assessments,
)


# ==================================================
# PROFESSIONAL VISUAL STYLE
# ==================================================

def _apply_trend_styles():
    st.markdown(
        """
        <style>
        .ta-intro {
            color: #64748B;
            font-size: 0.96rem;
            margin-top: -0.35rem;
            margin-bottom: 1.1rem;
        }
        .ta-section {
            color: #172554;
            font-size: 1.12rem;
            font-weight: 700;
            margin: 0.4rem 0 0.25rem 0;
        }
        .ta-caption {
            color: #64748B;
            font-size: 0.88rem;
            margin-bottom: 0.9rem;
        }
        div[data-testid="stMetric"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 13px;
            padding: 0.9rem 1rem;
            box-shadow: 0 3px 12px rgba(15, 23, 42, 0.045);
        }
        div[data-testid="stDataFrame"] {
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            overflow: hidden;
        }
        div[data-testid="stForm"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.1rem 1.2rem 0.9rem 1.2rem;
        }
        div[data-testid="stTabs"] button {
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _section(title, description=None):
    st.markdown(f"### :material/trending_up:  {title}")
    if description:
        st.caption(description)


def _style_chart(fig, height=360):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Arial, sans-serif", color="#334155", size=12),
        title_font=dict(size=16, color="#172554"),
        margin=dict(l=25, r=25, t=65, b=25),
        colorway=["#4F46E5", "#0F9D78", "#F59E0B", "#E11D48", "#64748B"],
        legend_title_font=dict(color="#334155"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#E2E8F0")
    fig.update_yaxes(gridcolor="#E9EEF5", zerolinecolor="#E2E8F0")
    return fig


# ==================================================
# 1. CALCULATE ASSESSMENT PERFORMANCE
# ==================================================

def prepare_assessment_data(assessments):
    records = []

    for assessment in assessments:
        marks = {subject: assessment[subject] for subject in SUBJECTS}
        average = sum(marks.values()) / len(SUBJECTS)
        total = sum(marks.values())
        failed_subjects = [
            subject.title()
            for subject, mark in marks.items()
            if mark < MIN_MARK
        ]

        records.append({
            "assessment_id": assessment["assessment_id"],
            "student_id": assessment["student_id"],
            "assessment_name": assessment["assessment_name"],
            "assessment_date": assessment["assessment_date"],
            "total": total,
            "average": round(average, 2),
            "failed_subjects": failed_subjects,
            **marks,
        })

    df = pd.DataFrame(records)

    if not df.empty:
        df["assessment_date"] = pd.to_datetime(df["assessment_date"])
        df = df.sort_values(["assessment_date", "assessment_id"])

    return df


# ==================================================
# 2. IDENTIFY PERFORMANCE TREND
# ==================================================

def identify_trend(history_df):
    if len(history_df) < 2:
        return "Insufficient Data"

    previous_average = history_df.iloc[-2]["average"]
    latest_average = history_df.iloc[-1]["average"]
    difference = latest_average - previous_average

    if difference > 2:
        return "Improving"
    elif difference < -2:
        return "Declining"

    return "Stable"


# ==================================================
# 3. EARLY WARNING ANALYSIS
# ==================================================

def analyze_student_risk(history_df):
    if history_df.empty:
        return {
            "risk_level": "No Assessment Data",
            "reason": "No assessment records available.",
            "recommendation": "Add assessment results to begin monitoring.",
        }

    latest = history_df.iloc[-1]
    average = latest["average"]
    failed_subjects = latest["failed_subjects"]
    decline = 0

    if len(history_df) >= 2:
        previous_average = history_df.iloc[-2]["average"]
        decline = previous_average - average

    if average < 50 or failed_subjects:
        reasons = []
        if average < 50:
            reasons.append("Average marks are below 50.")
        if failed_subjects:
            reasons.append("Below-pass marks in: " + ", ".join(failed_subjects))

        return {
            "risk_level": "High Risk",
            "reason": " ".join(reasons),
            "recommendation": (
                "Arrange individual academic support, review weak subjects "
                "and create a study plan."
            ),
        }

    if average < 65 or decline >= 10:
        reasons = []
        if average < 65:
            reasons.append("Average marks are below 65.")
        if decline >= 10:
            reasons.append(
                f"Average dropped by {decline:.2f} marks compared with the previous assessment."
            )

        return {
            "risk_level": "Needs Attention",
            "reason": " ".join(reasons),
            "recommendation": (
                "Monitor progress, identify learning difficulties "
                "and provide additional practice."
            ),
        }

    return {
        "risk_level": "Good Standing",
        "reason": "No major warning conditions detected.",
        "recommendation": (
            "Continue the current learning routine and maintain consistent performance."
        ),
    }


# ==================================================
# 4. ADD ASSESSMENT
# ==================================================

def render_add_assessment(students):
    _section(
        "Record assessment results",
        "Save a new set of subject marks to build the student's performance history.",
    )

    student_options = {student["id"]: student["name"] for student in students}

    with st.form("assessment_form"):
        selected_id = st.selectbox(
            "Select student",
            options=list(student_options.keys()),
            format_func=lambda student_id: f"{student_options[student_id]} ({student_id})",
        )

        assessment_name = st.text_input(
            "Assessment name",
            placeholder="Example: Term Test 01",
        )
        assessment_date = st.date_input("Assessment date")

        st.markdown("**Subject marks**")
        col1, col2 = st.columns(2)

        with col1:
            maths = st.number_input(
                "Maths", min_value=float(MIN_MARK),
                max_value=float(MAX_MARK), value=50.0, key="history_maths",
            )
            science = st.number_input(
                "Science", min_value=float(MIN_MARK),
                max_value=float(MAX_MARK), value=50.0, key="history_science",
            )

        with col2:
            english = st.number_input(
                "English", min_value=float(MIN_MARK),
                max_value=float(MAX_MARK), value=50.0, key="history_english",
            )
            ict = st.number_input(
                "ICT", min_value=float(MIN_MARK),
                max_value=float(MAX_MARK), value=50.0, key="history_ict",
            )

        submitted = st.form_submit_button(
            "Save assessment",
            use_container_width=True,
            type="primary",
        )

        if submitted:
            marks = {
                "maths": maths,
                "science": science,
                "english": english,
                "ict": ict,
            }

            try:
                add_assessment(selected_id, assessment_name, assessment_date, marks)
                st.success("Assessment results were saved successfully.")
                st.rerun()
            except ValueError as error:
                st.error(str(error))
            except Exception as error:
                st.error(f"Unable to save assessment: {error}")


# ==================================================
# 5. STUDENT PERFORMANCE TRENDS
# ==================================================

def render_student_trends(students):
    _section(
        "Student performance trends",
        "Track changes in overall average marks and individual subject performance.",
    )

    student_options = {student["id"]: student["name"] for student in students}
    selected_id = st.selectbox(
        "Select student",
        options=list(student_options.keys()),
        format_func=lambda student_id: f"{student_options[student_id]} ({student_id})",
        key="trend_student",
    )

    history_df = prepare_assessment_data(get_student_assessments(selected_id))

    if history_df.empty:
        st.info("No assessment history is available for this student. Add an assessment first.")
        return

    latest = history_df.iloc[-1]
    trend = identify_trend(history_df)

    col1, col2, col3 = st.columns(3)
    col1.metric("Latest average", f"{latest['average']:.2f}")
    col2.metric("Assessments recorded", len(history_df))
    col3.metric("Performance trend", trend)

    st.divider()
    st.markdown("**Overall average trend**")

    fig_trend = px.line(
        history_df,
        x="assessment_date",
        y="average",
        markers=True,
        hover_name="assessment_name",
        labels={
            "assessment_date": "Assessment date",
            "average": "Average marks",
        },
    )
    fig_trend.update_traces(
        line=dict(color="#4F46E5", width=3),
        marker=dict(size=9, color="#4F46E5", line=dict(color="#FFFFFF", width=2)),
    )
    fig_trend.update_yaxes(range=[0, 100])
    _style_chart(fig_trend, 380)
    st.plotly_chart(fig_trend, use_container_width=True)

    st.markdown("**Subject-wise progress**")
    subject_df = history_df.melt(
        id_vars=["assessment_name", "assessment_date"],
        value_vars=SUBJECTS,
        var_name="Subject",
        value_name="Marks",
    )
    subject_df["Subject"] = subject_df["Subject"].str.title()

    fig_subject = px.line(
        subject_df,
        x="assessment_date",
        y="Marks",
        color="Subject",
        markers=True,
        hover_name="assessment_name",
        labels={"assessment_date": "Assessment date", "Marks": "Marks"},
    )
    fig_subject.update_yaxes(range=[0, 100])
    fig_subject.update_traces(line=dict(width=2.5), marker=dict(size=7))
    _style_chart(fig_subject, 390)
    st.plotly_chart(fig_subject, use_container_width=True)

    st.markdown("**Assessment history**")
    display_df = history_df[
        ["assessment_name", "assessment_date", "maths", "science", "english", "ict", "total", "average"]
    ].copy()
    display_df["assessment_date"] = display_df["assessment_date"].dt.strftime("%Y-%m-%d")
    display_df.columns = [
        "Assessment", "Date", "Maths", "Science", "English", "ICT", "Total", "Average"
    ]
    st.dataframe(display_df, hide_index=True, use_container_width=True)

    if len(history_df) < 2:
        st.info(
            "Add another assessment to identify whether this student's performance "
            "is improving, declining or remaining stable."
        )


# ==================================================
# 6. EARLY WARNING SYSTEM
# ==================================================

def render_early_warning(students):
    _section(
        "Early warning system",
        "Review assessment-based indicators that may signal a need for academic support.",
    )

    all_assessments = get_all_assessments()
    if not all_assessments:
        st.info("No assessment data is available. Add assessment results to activate monitoring.")
        return

    all_assessment_df = prepare_assessment_data(all_assessments)
    warning_records = []
    students_without_history = 0

    for student in students:
        student_history = all_assessment_df[
            all_assessment_df["student_id"] == student["id"]
        ].copy()

        if student_history.empty:
            students_without_history += 1
            continue

        risk = analyze_student_risk(student_history)
        latest = student_history.iloc[-1]

        warning_records.append({
            "Student ID": student["id"],
            "Student name": student["name"],
            "Latest average": latest["average"],
            "Trend": identify_trend(student_history),
            "Risk level": risk["risk_level"],
            "Reason": risk["reason"],
            "Recommendation": risk["recommendation"],
        })

    warning_df = pd.DataFrame(warning_records)
    if warning_df.empty:
        st.info("No students with assessment history were found.")
        return

    high_risk = len(warning_df[warning_df["Risk level"] == "High Risk"])
    needs_attention = len(warning_df[warning_df["Risk level"] == "Needs Attention"])
    good_standing = len(warning_df[warning_df["Risk level"] == "Good Standing"])

    col1, col2, col3 = st.columns(3)
    col1.metric("High risk", high_risk)
    col2.metric("Needs attention", needs_attention)
    col3.metric("Good standing", good_standing)

    st.caption(f"Students without assessment history: {students_without_history}")
    st.divider()

    st.markdown("**Risk distribution**")
    risk_order = ["High Risk", "Needs Attention", "Good Standing"]
    risk_counts = (
        warning_df["Risk level"].value_counts()
        .reindex(risk_order, fill_value=0)
        .reset_index()
    )
    risk_counts.columns = ["Risk level", "Students"]

    fig_risk = px.pie(
        risk_counts,
        names="Risk level",
        values="Students",
        hole=0.52,
        color="Risk level",
        color_discrete_map={
            "High Risk": "#E11D48",
            "Needs Attention": "#F59E0B",
            "Good Standing": "#0F9D78",
        },
    )
    fig_risk.update_traces(
        textposition="inside",
        textinfo="percent+label",
        marker=dict(line=dict(color="#FFFFFF", width=3)),
    )
    _style_chart(fig_risk, 380)
    st.plotly_chart(fig_risk, use_container_width=True)

    st.markdown("**Filter students by risk level**")
    selected_risk = st.selectbox(
        "Risk category",
        ["All", "High Risk", "Needs Attention", "Good Standing"],
    )

    filtered_df = (
        warning_df if selected_risk == "All"
        else warning_df[warning_df["Risk level"] == selected_risk]
    )
    st.dataframe(filtered_df, hide_index=True, use_container_width=True)

    st.divider()
    st.markdown("**Individual student recommendations**")

    for record in warning_records:
        with st.expander(
            f"{record['Student name']} ({record['Student ID']}) — {record['Risk level']}"
        ):
            detail_col1, detail_col2 = st.columns(2)
            detail_col1.metric("Latest average", f"{record['Latest average']:.2f}")
            detail_col2.write(f"**Performance trend**  \n{record['Trend']}")
            st.write(f"**Reason**  \n{record['Reason']}")
            st.write(f"**Recommendation**  \n{record['Recommendation']}")


# ==================================================
# 7. MAIN PAGE
# ==================================================

def render_trend_analysis():
    _apply_trend_styles()
    create_history_table()

    students = get_all_students()

    st.markdown("# :material/trending_up: Performance Trends & Early Warning")
    st.markdown(
        '<p class="ta-intro">Monitor student progress over time and identify '
        'students who may benefit from additional academic support.</p>',
        unsafe_allow_html=True,
    )

    if not students:
        st.warning("Please add students before using performance monitoring.")
        return

    tab1, tab2, tab3 = st.tabs(
        ["Add assessment", "Performance trends", "Early warning system"]
    )

    with tab1:
        render_add_assessment(students)

    with tab2:
        render_student_trends(students)

    with tab3:
        render_early_warning(students)
