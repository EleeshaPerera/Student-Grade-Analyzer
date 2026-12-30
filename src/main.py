
# ==========================================
# STUDENT GRADE ANALYZER
# MAIN APPLICATION
# ==========================================

from src.config import APP_NAME

from src.data_manager import (
    load_students,
    validate_student
)

from src.grade_calculator import (
    analyze_student
)

from src.analytics import (
    rank_students,
    calculate_class_average,
    calculate_pass_rate,
    analyze_subjects
)

from src.report_generator import (
    display_student_report,
    display_class_report,
    export_to_csv
)


def main():

    """
    Main function of Student Grade Analyzer.
    """

    print("\n" + "=" * 60)

    print(APP_NAME)

    print("System initialized successfully!")

    print("=" * 60)

    # STEP 1: Load student data

    students = load_students()

    if not students:

        print("No student data available.")

        return

    print("\nTotal students loaded:", len(students))

    # STEP 2: Validate student data

    valid_students = []

    for student in students:

        is_valid, message = validate_student(student)

        if is_valid:

            valid_students.append(student)

        else:

            print(
                "Invalid student:",
                student.get("name", "Unknown"),
                "-",
                message
            )

    if not valid_students:

        print("No valid student records found.")

        return

    print("Valid student records:", len(valid_students))

    # STEP 3: Analyze individual students

    results = [

        analyze_student(student)

        for student in valid_students

    ]

    print("\nStudent analysis completed!")

    # STEP 4: Rank students

    ranked_students = rank_students(results)

    print("Student ranking completed!")

    # STEP 5: Calculate class average

    class_average = calculate_class_average(results)

    # STEP 6: Calculate pass rate

    pass_rate = calculate_pass_rate(results)

    # STEP 7: Analyze subjects

    subject_analysis = analyze_subjects(results)

    print("Class and subject analysis completed!")

    # STEP 8: Display individual reports

    display_student_report(ranked_students)

    # STEP 9: Display class report

    display_class_report(
        results,
        ranked_students,
        subject_analysis,
        class_average,
        pass_rate
    )

    # STEP 10: Export CSV report

    export_to_csv(ranked_students)

    print("\n" + "=" * 60)

    print("STUDENT GRADE ANALYZER COMPLETED SUCCESSFULLY!")

    print("=" * 60)


if __name__ == "__main__":

    main()
