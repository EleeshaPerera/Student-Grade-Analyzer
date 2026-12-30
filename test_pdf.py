
from src.database import get_all_students, get_student

from src.pdf_generator import (
    generate_individual_report,
    generate_class_report,
    generate_subject_report
)


def test_pdf_generation():

    print("===== PDF REPORT TESTING =====")

    # Get students from SQLite database
    students = get_all_students()

    if not students:
        print("No students found in database.")
        return

    # 1. Individual report
    student = get_student("S001")

    if student:
        generate_individual_report(student)

    # 2. Class report
    generate_class_report(students)

    # 3. Subject report
    generate_subject_report(students)

    print("\nAll PDF reports generated successfully!")


if __name__ == "__main__":
    test_pdf_generation()

