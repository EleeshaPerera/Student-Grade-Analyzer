
from src.performance_analysis import analyze_student


student = {
    "id": "S001",
    "name": "Amal",
    "marks": {
        "maths": 85,
        "science": 78,
        "english": 90,
        "ict": 88
    }
}

result = analyze_student(student)

print("STUDENT PERFORMANCE REPORT")
print("--------------------------")

for key, value in result.items():
    print(f"{key}: {value}")
