
import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import cm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image,
    PageBreak
)

from src.config import (
    PDF_REPORT_FOLDER,
    SUBJECTS
)

from src.grade_calculator import analyze_student
from src.performance_categorization import categorize_student


def create_pdf_folder():
    """Create PDF report folder."""

    os.makedirs(
        PDF_REPORT_FOLDER,
        exist_ok=True
    )


def get_styles():
    """Create reusable PDF text styles."""

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="ReportTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontSize=20,
            spaceAfter=15
        )
    )

    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading2"],
            fontSize=13,
            spaceBefore=12,
            spaceAfter=8
        )
    )

    styles.add(
        ParagraphStyle(
            name="NormalCenter",
            parent=styles["Normal"],
            alignment=TA_CENTER
        )
    )

    return styles


def calculate_student_result(student):
    """Calculate grade and category for one student."""

    result = analyze_student(student)

    result["category"] = categorize_student(result)

    return result


def create_student_table(student):
    """Create individual student marks table."""

    data = [
        ["Subject", "Marks", "Result"]
    ]

    for subject in SUBJECTS:

        mark = student["marks"][subject]

        result = (
            "Pass"
            if mark >= 35
            else "Fail"
        )

        data.append([
            subject.capitalize(),
            f"{mark:.2f}",
            result
        ])

    table = Table(
        data,
        colWidths=[6 * cm, 4 * cm, 4 * cm]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B64")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (1, 1), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 8)
        ])
    )

    return table


def generate_individual_report(student):
    """Generate PDF report for one student."""

    create_pdf_folder()

    result = calculate_student_result(student)

    filename = (
        f"{student['id']}_report.pdf"
    )

    filepath = os.path.join(
        PDF_REPORT_FOLDER,
        filename
    )

    document = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm
    )

    styles = get_stylesheet = get_styles()

    story = []

    story.append(
        Paragraph(
            "STUDENT GRADE ANALYZER",
            styles["ReportTitle"]
        )
    )

    story.append(
        Paragraph(
            "Individual Academic Performance Report",
            styles["NormalCenter"]
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Student Information",
            styles["SectionHeading"]
        )
    )

    information = [
        ["Student ID", result["id"]],
        ["Student Name", result["name"]],
        ["Average Marks", f"{result['average']:.2f}"],
        ["Total Marks", str(result["total"])],
        ["Grade", result["grade"]],
        ["Status", result["status"]],
        ["Performance Category", result["category"]]
    ]

    info_table = Table(
        information,
        colWidths=[6 * cm, 8 * cm]
    )

    info_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 0), (0, -1), colors.lightgrey),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("PADDING", (0, 0), (-1, -1), 8)
        ])
    )

    story.append(info_table)

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Subject-wise Marks",
            styles["SectionHeading"]
        )
    )

    story.append(
        create_student_table(result)
    )

    story.append(Spacer(1, 25))

    story.append(
        Paragraph(
            f"Report Generated: {datetime.now():%Y-%m-%d %H:%M}",
            styles["Normal"]
        )
    )

    document.build(story)

    print(f"Individual PDF report created: {filepath}")

    return filepath


def generate_class_report(results):
    """Generate a complete class performance PDF."""

    create_pdf_folder()

    if not results:
        raise ValueError("No student data available.")

    filename = "class_performance_report.pdf"

    filepath = os.path.join(
        PDF_REPORT_FOLDER,
        filename
    )

    document = SimpleDocTemplate(
        filepath,
        pagesize=A4
    )

    styles = get_styles()
    story = []

    analyzed_results = [
        calculate_student_result(student)
        for student in results
    ]

    total_students = len(analyzed_results)

    class_average = (
        sum(
            student["average"]
            for student in analyzed_results
        ) / total_students
    )

    pass_count = sum(
        1 for student in analyzed_results
        if student["status"] == "Pass"
    )

    pass_rate = (
        pass_count / total_students
    ) * 100

    story.append(
        Paragraph(
            "CLASS PERFORMANCE REPORT",
            styles["ReportTitle"]
        )
    )

    story.append(Spacer(1, 15))

    summary_data = [
        ["Metric", "Value"],
        ["Total Students", str(total_students)],
        ["Class Average", f"{class_average:.2f}"],
        ["Passed Students", str(pass_count)],
        ["Failed Students", str(total_students - pass_count)],
        ["Pass Rate", f"{pass_rate:.2f}%"]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[8 * cm, 6 * cm]
    )

    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B64")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8)
        ])
    )

    story.append(summary_table)

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "Student Performance Details",
            styles["SectionHeading"]
        )
    )

    data = [
        [
            "Rank",
            "Student",
            "Average",
            "Grade",
            "Status"
        ]
    ]

    ranked_results = sorted(
        analyzed_results,
        key=lambda student: student["total"],
        reverse=True
    )

    for rank, student in enumerate(
        ranked_results,
        start=1
    ):

        data.append([
            str(rank),
            student["name"],
            f"{student['average']:.2f}",
            student["grade"],
            student["status"]
        ])

    table = Table(
        data,
        repeatRows=1,
        colWidths=[
            1.5 * cm,
            5 * cm,
            3 * cm,
            2 * cm,
            2.5 * cm
        ]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B64")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(table)

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            f"Report Generated: {datetime.now():%Y-%m-%d %H:%M}",
            styles["Normal"]
        )
    )

    document.build(story)

    print(f"Class PDF report created: {filepath}")

    return filepath


def generate_subject_report(results):
    """Generate subject-wise performance PDF."""

    create_pdf_folder()

    if not results:
        raise ValueError("No student data available.")

    filepath = os.path.join(
        PDF_REPORT_FOLDER,
        "subject_performance_report.pdf"
    )

    document = SimpleDocTemplate(
        filepath,
        pagesize=A4
    )

    styles = get_styles()
    story = []

    story.append(
        Paragraph(
            "SUBJECT PERFORMANCE REPORT",
            styles["ReportTitle"]
        )
    )

    data = [
        [
            "Subject",
            "Average",
            "Highest",
            "Lowest"
        ]
    ]

    for subject in SUBJECTS:

        marks = [
            student["marks"][subject]
            for student in results
        ]

        average = sum(marks) / len(marks)

        data.append([
            subject.capitalize(),
            f"{average:.2f}",
            f"{max(marks):.2f}",
            f"{min(marks):.2f}"
        ])

    table = Table(
        data,
        colWidths=[
            4 * cm,
            3.5 * cm,
            3.5 * cm,
            3.5 * cm
        ]
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B64")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 8)
        ])
    )

    story.append(Spacer(1, 20))
    story.append(table)

    document.build(story)

    print(f"Subject PDF report created: {filepath}")

    return filepath


def add_chart_to_report(story, chart_path, width=16 * cm):
    """Add an existing chart image to a PDF story."""

    if os.path.exists(chart_path):

        chart = Image(chart_path)

        chart.drawWidth = width
        chart.drawHeight = width * 0.55

        story.append(chart)
        story.append(Spacer(1, 15))
