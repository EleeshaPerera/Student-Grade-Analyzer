import pandas as pd
import streamlit as st
import plotly.express as px

from src.database import get_all_students
from src.performance_analysis import analyze_student
from src.config import SUBJECTS


# ==================================================
# PROFESSIONAL VISUAL STYLE
# ==================================================

def _apply_performance_styles():
    st.markdown(
        """
        <style>
        .pa-intro {
            color: #64748B;
            font-size: 0.96rem;
            margin-top: -0.35rem;
            margin-bottom: 1.1rem;
        }
        .pa-section {
            color: #172554;
            font-size: 1.12rem;
            font-weight: 700;
            margin: 0.45rem 0 0.25rem 0;
        }
        .pa-section-caption {
            color: #64748B;
            font-size: 0.88rem;
            margin: 0 0 0.9rem 0;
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
        div[data-testid="stTabs"] button {
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _section(title, description=None):
    st.markdown(f"### :material/analytics:  {title}")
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
        legend_title_font=dict(color="#334155"),
        margin=dict(l=25, r=25, t=65, b=25),
        colorway=["#4F46E5", "#0F9D78", "#F59E0B", "#E11D48", "#64748B"],
    )
    fig.update_xaxes(showgrid=False, linecolor="#E2E8F0")
    fig.update_yaxes(gridcolor="#E9EEF5", zerolinecolor="#E2E8F0")
    return fig


# ==================================================
# MAIN PERFORMANCE ANALYSIS
# ==================================================

def render_performance_analysis():

    _apply_performance_styles()

    st.markdown("# :material/analytics: Student Performance Analysis")
    st.markdown(
        '<p class="pa-intro">Explore academic results, statistical patterns, '
        'subject performance and student comparisons.</p>',
        unsafe_allow_html=True,
    )

    # 1. LOAD STUDENT DATA
    students = get_all_students()

    if not students:
        st.warning("No student records are available.")
        return

    results = [analyze_student(student) for student in students]
    df = pd.DataFrame(results)

    complete_df = df[df["status"] != "Incomplete"].copy()
    incomplete_count = len(df) - len(complete_df)

    if complete_df.empty:
        st.warning("No complete student records are available for performance analysis.")
        return

    complete_students = [
        student for student in students
        if all(
            subject in student["marks"]
            and student["marks"][subject] is not None
            for subject in SUBJECTS
        )
    ]

    # 2. OVERALL PERFORMANCE
    _section(
        "Overall performance",
        "A summary of the current academic performance across registered students.",
    )

    total_students = len(students)
    class_average = complete_df["average"].mean()
    passed_students = len(complete_df[complete_df["status"] == "Pass"])
    failed_students = len(complete_df[complete_df["status"] == "Fail"])
    pass_rate = (passed_students / len(complete_df)) * 100
    at_risk_students = len(
        complete_df[
            (complete_df["average"] < 50)
            | (complete_df["status"] == "Fail")
        ]
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total students", total_students)
    col2.metric("Class average", f"{class_average:.2f}")
    col3.metric("Pass rate", f"{pass_rate:.1f}%")
    col4.metric("At-risk students", at_risk_students)

    st.caption(
        f"Passed: {passed_students}  |  Failed: {failed_students}  |  "
        f"Incomplete records: {incomplete_count}"
    )
    st.divider()

    # 3. GRADE DISTRIBUTION
    _section("Grade distribution", "Distribution of grades among complete student records.")

    grade_order = ["A", "B", "C", "S", "F"]
    grade_counts = (
        complete_df["grade"].value_counts()
        .reindex(grade_order, fill_value=0)
        .reset_index()
    )
    grade_counts.columns = ["Grade", "Students"]

    fig_grade = px.pie(
        grade_counts,
        names="Grade",
        values="Students",
        hole=0.52,
        color="Grade",
        color_discrete_map={
            "A": "#0F9D78",
            "B": "#4F46E5",
            "C": "#0EA5E9",
            "S": "#F59E0B",
            "F": "#E11D48",
        },
    )
    fig_grade.update_traces(
        textposition="inside",
        textinfo="percent+label",
        marker=dict(line=dict(color="#FFFFFF", width=3)),
    )
    _style_chart(fig_grade, 390)
    st.plotly_chart(fig_grade, use_container_width=True)

    st.divider()

    # 4. SUBJECT-WISE PERFORMANCE
    _section("Subject-wise performance", "Compare average marks across all subjects.")

    subject_records = []
    for subject in SUBJECTS:
        marks = [student["marks"][subject] for student in complete_students]
        if marks:
            subject_records.append({
                "Subject": subject.title(),
                "Average Marks": sum(marks) / len(marks),
            })

    subject_df = pd.DataFrame(subject_records)
    fig_subject = px.bar(
        subject_df,
        x="Subject",
        y="Average Marks",
        text_auto=".2f",
        color="Average Marks",
        color_continuous_scale=["#C7D2FE", "#4F46E5", "#172554"],
    )
    fig_subject.update_yaxes(range=[0, 100], title="Average marks")
    fig_subject.update_xaxes(title=None)
    fig_subject.update_traces(
        textposition="outside",
        marker_line_width=0,
        cliponaxis=False,
    )
    fig_subject.update_coloraxes(showscale=False)
    _style_chart(fig_subject, 380)
    st.plotly_chart(fig_subject, use_container_width=True)

    st.divider()

    # 5. ADVANCED STATISTICAL ANALYSIS
    _section(
        "Advanced statistical analysis",
        "Statistical measures describing the distribution of student average marks.",
    )

    averages = complete_df["average"]
    mean_value = averages.mean()
    median_value = averages.median()
    modes = averages.mode()
    mode_value = ", ".join(f"{value:.2f}" for value in modes) if not modes.empty else "No mode"
    std_value = averages.std()
    variance_value = averages.var()
    std_value = 0 if pd.isna(std_value) else std_value
    variance_value = 0 if pd.isna(variance_value) else variance_value
    q1, q2, q3 = (
        averages.quantile(0.25),
        averages.quantile(0.50),
        averages.quantile(0.75),
    )
    minimum, maximum = averages.min(), averages.max()
    data_range = maximum - minimum

    stat_col1, stat_col2, stat_col3 = st.columns(3)
    stat_col1.metric("Mean", f"{mean_value:.2f}")
    stat_col2.metric("Median", f"{median_value:.2f}")
    stat_col3.metric("Mode", mode_value)

    stat_col4, stat_col5, stat_col6 = st.columns(3)
    stat_col4.metric("Standard deviation", f"{std_value:.2f}")
    stat_col5.metric("Variance", f"{variance_value:.2f}")
    stat_col6.metric("Range", f"{data_range:.2f}")

    st.markdown("**Quartile analysis**")
    quartile_df = pd.DataFrame({
        "Statistical measure": ["Minimum", "Q1 (25%)", "Q2 (50% - Median)", "Q3 (75%)", "Maximum"],
        "Value": [minimum, q1, q2, q3, maximum],
    })
    st.dataframe(quartile_df, hide_index=True, use_container_width=True)

    st.markdown("**Subject statistical summary**")
    subject_statistics = []
    for subject in SUBJECTS:
        subject_marks = [student["marks"][subject] for student in complete_students]
        series = pd.Series(subject_marks)
        subject_statistics.append({
            "Subject": subject.title(),
            "Mean": round(series.mean(), 2),
            "Median": round(series.median(), 2),
            "Standard deviation": round(series.std(), 2) if len(series) > 1 else 0,
            "Minimum": series.min(),
            "Maximum": series.max(),
        })

    st.dataframe(
        pd.DataFrame(subject_statistics),
        hide_index=True,
        use_container_width=True,
    )
    st.divider()

    # 6. STUDENT COMPARISON
    _section(
        "Student comparison",
        "Select students to compare subject marks and overall academic performance.",
    )

    student_names = {student["id"]: student["name"] for student in complete_students}
    student_ids = list(student_names.keys())

    selected_ids = st.multiselect(
        "Select students to compare",
        options=student_ids,
        default=student_ids[:2],
        format_func=lambda student_id: f"{student_names[student_id]} ({student_id})",
    )

    if not selected_ids:
        st.info("Select at least one student to view the comparison.")
    else:
        selected_students = [
            student for student in complete_students
            if student["id"] in selected_ids
        ]

        comparison_records = []
        for student in selected_students:
            for subject in SUBJECTS:
                comparison_records.append({
                    "Student": f"{student['name']} ({student['id']})",
                    "Subject": subject.title(),
                    "Marks": student["marks"][subject],
                })

        comparison_df = pd.DataFrame(comparison_records)
        fig_comparison = px.bar(
            comparison_df,
            x="Subject",
            y="Marks",
            color="Student",
            barmode="group",
            text_auto=True,
        )
        fig_comparison.update_yaxes(range=[0, 100], title="Marks")
        fig_comparison.update_xaxes(title=None)
        fig_comparison.update_traces(textposition="outside", cliponaxis=False)
        _style_chart(fig_comparison, 400)
        st.plotly_chart(fig_comparison, use_container_width=True)

        selected_results = complete_df[complete_df["id"].isin(selected_ids)].copy()
        fig_average = px.bar(
            selected_results,
            x="name",
            y="average",
            color="average",
            text_auto=".2f",
            color_continuous_scale=["#C7D2FE", "#4F46E5", "#172554"],
        )
        fig_average.update_yaxes(range=[0, 100], title="Average marks")
        fig_average.update_xaxes(title=None)
        fig_average.update_traces(textposition="outside", cliponaxis=False)
        fig_average.update_coloraxes(showscale=False)
        _style_chart(fig_average, 360)
        st.plotly_chart(fig_average, use_container_width=True)

        st.markdown("**Comparison details**")
        comparison_table = selected_results[
            ["id", "name", "total", "average", "grade", "status", "best_subject", "weakest_subject"]
        ].rename(columns={
            "id": "Student ID",
            "name": "Student name",
            "total": "Total",
            "average": "Average",
            "grade": "Grade",
            "status": "Status",
            "best_subject": "Best subject",
            "weakest_subject": "Weakest subject",
        })
        st.dataframe(comparison_table, hide_index=True, use_container_width=True)

    st.divider()

    # 7. TOP PERFORMING STUDENTS
    _section("Top performing students", "The five highest average scores in the current dataset.")

    top_students = complete_df.sort_values("average", ascending=False).head(5)
    top_display = top_students[["id", "name", "total", "average", "grade"]].rename(
        columns={
            "id": "Student ID",
            "name": "Student name",
            "total": "Total",
            "average": "Average",
            "grade": "Grade",
        }
    )
    st.dataframe(top_display, hide_index=True, use_container_width=True)

    st.divider()

    # 8. WEAKEST SUBJECT ANALYSIS
    _section("Weak subject analysis", "Subjects most frequently identified as a student's weakest area.")

    weakest_counts = complete_df["weakest_subject"].value_counts().reset_index()
    weakest_counts.columns = ["Subject", "Number of students"]

    fig_weakest = px.bar(
        weakest_counts,
        x="Subject",
        y="Number of students",
        text_auto=True,
        color="Number of students",
        color_continuous_scale=["#FDE68A", "#F59E0B", "#B45309"],
    )
    fig_weakest.update_xaxes(title=None)
    fig_weakest.update_yaxes(title="Number of students")
    fig_weakest.update_traces(textposition="outside", cliponaxis=False)
    fig_weakest.update_coloraxes(showscale=False)
    _style_chart(fig_weakest, 350)
    st.plotly_chart(fig_weakest, use_container_width=True)

    st.divider()

    # 9. DETAILED PERFORMANCE REPORT
    _section("Detailed performance report", "Review the calculated performance indicators for every student.")

    st.dataframe(
        df.rename(columns={
            "id": "Student ID",
            "name": "Student name",
            "total": "Total",
            "average": "Average",
            "grade": "Grade",
            "status": "Status",
            "best_subject": "Best subject",
            "weakest_subject": "Weakest subject",
            "performance": "Performance category",
        }),
        hide_index=True,
        use_container_width=True,
    )
    st.caption(
        f"Complete records: {len(complete_df)}  |  Incomplete records: {incomplete_count}"
    )
