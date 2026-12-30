
from src.data_manager import load_students
from src.grade_calculator import analyze_student
from src.statistics_analysis import (
    analyze_class_statistics,
    analyze_subject_statistics
)

students = load_students()

results = [
    analyze_student(student)
    for student in students
]

analyze_class_statistics(results)

analyze_subject_statistics(results)
