
# ==========================================
# REPORT GENERATOR
# ==========================================

import csv
import os

from src.config import (
    SUBJECTS,
    REPORT_FOLDER,
    CSV_REPORT_FILE,
    APP_NAME
)


def display_student_report(ranked_students):

    """
    Display individual student results.
    """

    print("\n" + "=" * 60)

    print("STUDENT PERFORMANCE REPORT")

    print("=" * 60)

    for student in ranked_students:

        print("\nStudent ID:", student["id"])

        print("Student Name:", student["name"])

        print("Marks:")

        for subject, mark in student["marks"].items():

            print(f"  {subject.title()}: {mark}")

        print("Total:", student["total"])

        print("Average:", student["average"])

        print("Grade:", student["grade"])

        print("Status:", student["status"])

        print("Rank:", student["rank"])

        print("-" * 40)


def display_class_report(
    results,
    ranked_students,
    subject_analysis,
    class_average,
    pass_rate
):

    """
    Display overall class performance.
    """

    print("\n" + "=" * 60)

    print("CLASS PERFORMANCE SUMMARY")

    print("=" * 60)

    print("Application:", APP_NAME)

    print("Total Students:", len(results))

    print("Class Average:", class_average)

    print("Pass Rate:", pass_rate, "%")

    top_student = ranked_students[0] if ranked_students else None

    if top_student:

        print(
            "Top Student:",
            top_student["name"],
            "-",
            top_student["average"]
        )

    print("\nSUBJECT PERFORMANCE")

    print("-" * 40)

    for subject, details in subject_analysis.items():

        print("\nSubject:", subject.title())

        print("Average:", details["average"])

        print("Highest:", details["highest"])

        print("Lowest:", details["lowest"])


def export_to_csv(ranked_students):

    """
    Export student results to a CSV file.
    """

    os.makedirs(REPORT_FOLDER, exist_ok=True)

    fieldnames = [
        "rank",
        "student_id",
        "name",
        *SUBJECTS,
        "total",
        "average",
        "grade",
        "status"
    ]

    with open(
        CSV_REPORT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for student in ranked_students:

            row = {

                "rank": student["rank"],

                "student_id": student["id"],

                "name": student["name"],

                "total": student["total"],

                "average": student["average"],

                "grade": student["grade"],

                "status": student["status"]

            }

            for subject in SUBJECTS:

                row[subject] = student["marks"][subject]

            writer.writerow(row)

    print("\nCSV report successfully generated!")

    print("Saved location:", CSV_REPORT_FILE)
