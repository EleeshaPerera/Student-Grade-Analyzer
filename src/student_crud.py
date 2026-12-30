
from src.database import (
    add_student,
    get_all_students,
    get_student,
    update_student,
    delete_student
)

from src.config import SUBJECTS


def input_student_marks():
    """Get marks for all subjects from the user."""

    marks = {}

    for subject in SUBJECTS:

        while True:

            try:
                value = float(
                    input(f"Enter {subject} marks: ")
                )

                if 0 <= value <= 100:
                    marks[subject] = value
                    break

                print("Marks must be between 0 and 100.")

            except ValueError:
                print("Please enter a valid number.")

    return marks


def add_new_student():
    """Create a new student record."""

    print("\n===== ADD NEW STUDENT =====")

    student_id = input("Enter student ID: ").strip()
    name = input("Enter student name: ").strip()

    marks = input_student_marks()

    try:
        add_student(student_id, name, marks)
        print("Student added successfully!")

    except ValueError as error:
        print(f"Error: {error}")


def view_all_students():
    """Display all student records."""

    print("\n===== ALL STUDENTS =====")

    students = get_all_students()

    if not students:
        print("No students found.")
        return

    for student in students:

        print("\n-------------------------")

        print(f"ID: {student['id']}")
        print(f"Name: {student['name']}")

        for subject, mark in student["marks"].items():
            print(f"{subject}: {mark}")


def search_student():
    """Search for one student by ID."""

    print("\n===== SEARCH STUDENT =====")

    student_id = input("Enter student ID: ").strip()

    student = get_student(student_id)

    if student is None:
        print("Student not found.")
        return

    print(f"\nStudent ID: {student['id']}")
    print(f"Name: {student['name']}")

    for subject, mark in student["marks"].items():
        print(f"{subject}: {mark}")


def edit_student():
    """Update an existing student's information."""

    print("\n===== UPDATE STUDENT =====")

    student_id = input("Enter student ID: ").strip()

    student = get_student(student_id)

    if student is None:
        print("Student not found.")
        return

    print(f"Current name: {student['name']}")

    new_name = input(
        "Enter new name: "
    ).strip()

    if not new_name:
        new_name = student["name"]

    print("\nEnter updated marks:")

    marks = input_student_marks()

    try:
        update_student(
            student_id,
            new_name,
            marks
        )

        print("Student updated successfully!")

    except ValueError as error:
        print(f"Error: {error}")


def remove_student():
    """Delete a student from the database."""

    print("\n===== DELETE STUDENT =====")

    student_id = input("Enter student ID: ").strip()

    student = get_student(student_id)

    if student is None:
        print("Student not found.")
        return

    print(f"Student: {student['name']}")

    confirmation = input(
        "Are you sure you want to delete? (yes/no): "
    ).strip().lower()

    if confirmation == "yes":

        deleted = delete_student(student_id)

        if deleted:
            print("Student deleted successfully!")

    else:
        print("Delete operation cancelled.")


def main():
    """Display the student management menu."""

    while True:

        print("\n================================")
        print(" STUDENT GRADE ANALYZER - CRUD")
        print("================================")

        print("1. Add Student")
        print("2. View All Students")
        print("3. Search Student")
        print("4. Update Student")
        print("5. Delete Student")
        print("6. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            add_new_student()

        elif choice == "2":
            view_all_students()

        elif choice == "3":
            search_student()

        elif choice == "4":
            edit_student()

        elif choice == "5":
            remove_student()

        elif choice == "6":
            print("Exiting Student Management System.")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
