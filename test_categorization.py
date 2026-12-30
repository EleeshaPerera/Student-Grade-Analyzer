
from src.data_manager import load_students
from src.grade_calculator import analyze_student
from src.performance_categorization import (
    categorize_all_students,
    display_categories
)

students = load_students()

results = [
    analyze_student(student)
    for student in students
]

results = categorize_all_students(results)

display_categories(results)
