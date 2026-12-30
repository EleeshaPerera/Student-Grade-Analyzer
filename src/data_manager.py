
# ==========================================
# DATA MANAGER
# ==========================================

import csv

from src.config import (
    SUBJECTS,
    MIN_MARK,
    MAX_MARK,
    DATA_FILE
)


def load_students():

    """
    Load student information from CSV file.
    """

    students = []

    try:

        with open(DATA_FILE, "r", newline="", encoding="utf-8") as file:

            reader = csv.DictReader(file)

            for row in reader:

                student = {
                    "id": row["student_id"],
                    "name": row["name"],
                    "marks": {}
                }

                for subject in SUBJECTS:

                    student["marks"][subject] = int(row[subject])

                students.append(student)

        return students

    except FileNotFoundError:

        print("Error: Student data file not found.")

        return []

    except (KeyError, ValueError) as error:

        print("Error reading student data:", error)

        return []


def validate_student(student):

    """
    Validate student information and marks.
    """

    if not student.get("id"):

        return False, "Student ID is missing."

    if not student.get("name"):

        return False, "Student name is missing."

    marks = student.get("marks")

    if not isinstance(marks, dict):

        return False, "Invalid marks information."

    for subject in SUBJECTS:

        if subject not in marks:

            return False, f"{subject} marks are missing."

        mark = marks[subject]

        if not isinstance(mark, (int, float)):

            return False, f"Invalid mark for {subject}."

        if mark < MIN_MARK or mark > MAX_MARK:

            return False, f"{subject} mark must be between 0 and 100."

    return True, "Student data is valid."
