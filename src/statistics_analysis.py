
from statistics import (
    mean,
    median,
    mode,
    multimode,
    stdev,
    variance
)


def analyze_marks(marks):
    """Calculate statistical values of marks."""

    if not marks:
        return None

    results = {
        "mean": mean(marks),
        "median": median(marks),
        "mode": multimode(marks),
        "minimum": min(marks),
        "maximum": max(marks)
    }

    if len(marks) > 1:
        results["standard_deviation"] = stdev(marks)
        results["variance"] = variance(marks)
    else:
        results["standard_deviation"] = 0
        results["variance"] = 0

    return results


def analyze_class_statistics(results):
    """Analyze overall class performance."""

    if not results:
        print("No student results available.")
        return

    averages = [
        student["average"]
        for student in results
    ]

    stats = analyze_marks(averages)

    print("\n===== ADVANCED CLASS STATISTICS =====")

    print(f"Mean: {stats['mean']:.2f}")
    print(f"Median: {stats['median']:.2f}")
    print(f"Mode: {stats['mode']}")
    print(f"Minimum: {stats['minimum']:.2f}")
    print(f"Maximum: {stats['maximum']:.2f}")

    print(
        "Standard Deviation: "
        f"{stats['standard_deviation']:.2f}"
    )

    print(
        "Variance: "
        f"{stats['variance']:.2f}"
    )

    return stats


def analyze_subject_statistics(results):
    """Calculate statistical values for each subject."""

    subjects = ["maths", "science", "english", "ict"]

    print("\n===== SUBJECT STATISTICS =====")

    subject_results = {}

    for subject in subjects:

        marks = [
            student["marks"][subject]
            for student in results
        ]

        stats = analyze_marks(marks)

        subject_results[subject] = stats

        print(f"\nSubject: {subject}")

        for key, value in stats.items():
            print(f"{key}: {value}")

    return subject_results
