
# ==========================================
# GRADE CALCULATOR
# ==========================================

from src.config import (
    SUBJECTS,
    PASS_MARK,
    GRADE_CRITERIA
)


def calculate_total(marks):

    """
    Calculate total marks.
    """

    return sum(marks.values())


def calculate_average(marks):

    """
    Calculate average marks.
    """

    total = calculate_total(marks)

    return total / len(SUBJECTS)


def calculate_grade(average):

    """
    Calculate grade using average marks.
    """

    for grade, minimum_mark in GRADE_CRITERIA.items():

        if average >= minimum_mark:

            return grade

    return "F"


def calculate_status(marks):

    """
    Calculate pass or fail status.

    A student passes only if all subjects
    have marks equal to or above PASS_MARK.
    """

    for subject in SUBJECTS:

        if marks[subject] < PASS_MARK:

            return "Fail"

    return "Pass"


def analyze_student(student):

    """
    Analyze one student's complete performance.
    """

    marks = student["marks"]

    total = calculate_total(marks)

    average = calculate_average(marks)

    grade = calculate_grade(average)

    status = calculate_status(marks)

    result = {

        "id": student["id"],

        "name": student["name"],

        "marks": marks,

        "total": total,

        "average": round(average, 2),

        "grade": grade,

        "status": status

    }

    return result
