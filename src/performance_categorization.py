
def categorize_student(student):
    """Categorize a student based on performance."""

    average = student["average"]
    status = student["status"]

    # Check whether the student has failed a subject
    if status == "Fail":
        return "At Risk"

    if average >= 75:
        return "Excellent"

    elif average >= 65:
        return "Good"

    elif average >= 50:
        return "Average"

    elif average >= 35:
        return "Pass"

    else:
        return "At Risk"


def categorize_all_students(results):
    """Add performance category to every student."""

    for student in results:

        category = categorize_student(student)

        student["category"] = category

    return results


def display_categories(results):
    """Display categorized student results."""

    print("\n===== PERFORMANCE CATEGORIES =====")

    categories = {}

    for student in results:

        category = student["category"]

        categories.setdefault(category, [])

        categories[category].append(student)

    for category, students in categories.items():

        print(f"\n{category}: {len(students)} students")

        for student in students:

            print(
                f"{student['name']} - "
                f"{student['average']:.2f}"
            )

    return categories
