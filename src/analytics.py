
# ==========================================
# ANALYTICS
# ==========================================

from src.config import SUBJECTS


def rank_students(results):

    """
    Rank students according to total marks.
    """

    ranked_students = sorted(
        results,
        key=lambda student: student["total"],
        reverse=True
    )

    for rank, student in enumerate(ranked_students, start=1):

        student["rank"] = rank

    return ranked_students


def calculate_class_average(results):

    """
    Calculate average performance of the class.
    """

    if not results:

        return 0

    total_average = sum(
        student["average"] for student in results
    )

    return round(total_average / len(results), 2)


def get_top_student(ranked_students):

    """
    Find the highest performing student.
    """

    if not ranked_students:

        return None

    return ranked_students[0]


def get_lowest_student(ranked_students):

    """
    Find the lowest performing student.
    """

    if not ranked_students:

        return None

    return ranked_students[-1]


def calculate_pass_rate(results):

    """
    Calculate percentage of students who passed.
    """

    if not results:

        return 0

    passed_students = sum(
        1 for student in results
        if student["status"] == "Pass"
    )

    pass_rate = (passed_students / len(results)) * 100

    return round(pass_rate, 2)


def analyze_subjects(results):

    """
    Analyze average marks for each subject.
    """

    subject_analysis = {}

    if not results:

        return subject_analysis

    for subject in SUBJECTS:

        marks = [
            student["marks"][subject]
            for student in results
        ]

        average = sum(marks) / len(marks)

        highest = max(marks)

        lowest = min(marks)

        subject_analysis[subject] = {

            "average": round(average, 2),

            "highest": highest,

            "lowest": lowest

        }

    return subject_analysis
