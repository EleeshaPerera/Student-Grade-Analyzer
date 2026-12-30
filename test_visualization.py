
from src.data_manager import load_students
from src.grade_calculator import analyze_student
from src.analytics import rank_students
from src.visualization import generate_all_charts

# Load students from CSV
students = load_students()

# Analyze student results
results = [
    analyze_student(student)
    for student in students
]

# Rank students
results = rank_students(results)

# Generate charts
generate_all_charts(results)
