
from src.assessment_history import (
    create_history_table,
    get_all_assessments
)

from src.database import get_all_students


# Create assessment history table
create_history_table()

print("Assessment History Table Created Successfully!")

# Check existing students
students = get_all_students()

print("\nExisting Students:", len(students))

# Check saved assessment records
assessments = get_all_assessments()

print("Assessment Records:", len(assessments))

print("\nDatabase test completed successfully!")
