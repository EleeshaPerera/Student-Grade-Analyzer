
from src.config import SUBJECTS, MIN_MARK


def calculate_total(marks):
    """Calculate total marks of a student."""

    return sum(marks.values())


def calculate_average(marks):
    """Calculate average marks of a student."""

    if not marks:
        return 0

    return calculate_total(marks) / len(marks)


def calculate_grade(average):
    """Determine student grade based on average marks."""

    if average >= 75:
        return "A"
    elif average >= 65:
        return "B"
    elif average >= 50:
        return "C"
    elif average >= MIN_MARK:
        return "S"
    else:
        return "F"


def calculate_status(marks):
    """Determine whether a student passes or fails."""

    if not marks:
        return "Incomplete"

    if any(mark < MIN_MARK for mark in marks.values()):
        return "Fail"

    return "Pass"


def find_best_subject(marks):
    """Identify the subject with the highest marks."""

    if not marks:
        return "N/A"

    best_subject = max(marks, key=marks.get)

    return best_subject.title()


def find_weakest_subject(marks):
    """Identify the subject with the lowest marks."""

    if not marks:
        return "N/A"

    weakest_subject = min(marks, key=marks.get)

    return weakest_subject.title()


def categorize_performance(average):
    """Categorize student performance."""

    if average >= 75:
        return "Excellent"
    elif average >= 65:
        return "Good"
    elif average >= 50:
        return "Average"
    else:
        return "Needs Improvement"


def analyze_student(student):
    """Perform complete performance analysis for one student."""

    marks = student.get("marks", {})

    if not all(subject in marks and marks[subject] is not None
               for subject in SUBJECTS):
        return {
            "id": student.get("id", ""),
            "name": student.get("name", ""),
            "total": None,
            "average": None,
            "grade": "N/A",
            "status": "Incomplete",
            "best_subject": "N/A",
            "weakest_subject": "N/A",
            "performance": "Incomplete"
        }

    total = calculate_total(marks)
    average = calculate_average(marks)
    grade = calculate_grade(average)
    status = calculate_status(marks)

    return {
        "id": student.get("id", ""),
        "name": student.get("name", ""),
        "total": total,
        "average": round(average, 2),
        "grade": grade,
        "status": status,
        "best_subject": find_best_subject(marks),
        "weakest_subject": find_weakest_subject(marks),
        "performance": categorize_performance(average)
    }
