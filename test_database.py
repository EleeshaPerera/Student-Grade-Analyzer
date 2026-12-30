
from src.database import (
    create_tables,
    add_student,
    get_all_students,
    get_student,
    update_student,
    delete_student
)


def run_database_tests():

    print("===== DATABASE TESTING =====")

    # 1. Create tables
    create_tables()

    # 2. Add a temporary test student
    test_id = "TEST001"

    test_marks = {
        "maths": 80,
        "science": 75,
        "english": 85,
        "ict": 90
    }

    # Remove old test record if it exists
    if get_student(test_id):
        delete_student(test_id)

    add_student(
        test_id,
        "Test Student",
        test_marks
    )

    print("PASS: Add student")

    # 3. Read student
    student = get_student(test_id)

    assert student is not None
    assert student["name"] == "Test Student"

    print("PASS: Read student")

    # 4. Update student
    updated_marks = {
        "maths": 90,
        "science": 85,
        "english": 95,
        "ict": 100
    }

    update_student(
        test_id,
        "Updated Student",
        updated_marks
    )

    updated_student = get_student(test_id)

    assert updated_student["name"] == "Updated Student"
    assert updated_student["marks"]["maths"] == 90

    print("PASS: Update student")

    # 5. Read all students
    students = get_all_students()

    assert any(
        student["id"] == test_id
        for student in students
    )

    print("PASS: Read all students")

    # 6. Delete test student
    delete_student(test_id)

    assert get_student(test_id) is None

    print("PASS: Delete student")

    print("\nAll database tests passed!")


if __name__ == "__main__":
    run_database_tests()
