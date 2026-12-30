
import os
import matplotlib.pyplot as plt
import seaborn as sns

# Project report folder
CHART_FOLDER = "reports/charts"


def create_chart_folder():
    """Create folder for saving charts."""

    os.makedirs(CHART_FOLDER, exist_ok=True)


def plot_student_averages(results):
    """Display average marks of each student."""

    create_chart_folder()

    names = [student["name"] for student in results]
    averages = [student["average"] for student in results]

    plt.figure(figsize=(12, 6))

    sns.barplot(
        x=names,
        y=averages
    )

    plt.title("Student Average Marks")
    plt.xlabel("Students")
    plt.ylabel("Average Marks")

    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig(
        f"{CHART_FOLDER}/student_averages.png"
    )

    plt.show()
    plt.close()


def plot_grade_distribution(results):
    """Display student grade distribution."""

    create_chart_folder()

    grade_counts = {}

    for student in results:
        grade = student["grade"]

        grade_counts[grade] = (
            grade_counts.get(grade, 0) + 1
        )

    plt.figure(figsize=(7, 7))

    plt.pie(
        grade_counts.values(),
        labels=grade_counts.keys(),
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Grade Distribution")

    plt.savefig(
        f"{CHART_FOLDER}/grade_distribution.png"
    )

    plt.show()
    plt.close()


def plot_subject_averages(results):
    """Display average marks of each subject."""

    create_chart_folder()

    subjects = ["maths", "science", "english", "ict"]

    subject_averages = {}

    for subject in subjects:

        marks = [
            student["marks"][subject]
            for student in results
        ]

        subject_averages[subject] = (
            sum(marks) / len(marks)
            if marks else 0
        )

    plt.figure(figsize=(9, 5))

    sns.barplot(
        x=list(subject_averages.keys()),
        y=list(subject_averages.values())
    )

    plt.title("Subject-wise Average Marks")
    plt.xlabel("Subjects")
    plt.ylabel("Average Marks")

    plt.ylim(0, 100)
    plt.tight_layout()

    plt.savefig(
        f"{CHART_FOLDER}/subject_averages.png"
    )

    plt.show()
    plt.close()


def plot_marks_distribution(results):
    """Display distribution of student average marks."""

    create_chart_folder()

    averages = [
        student["average"]
        for student in results
    ]

    plt.figure(figsize=(9, 5))

    sns.histplot(
        averages,
        bins=10,
        kde=True
    )

    plt.title("Student Marks Distribution")
    plt.xlabel("Average Marks")
    plt.ylabel("Number of Students")

    plt.tight_layout()

    plt.savefig(
        f"{CHART_FOLDER}/marks_distribution.png"
    )

    plt.show()
    plt.close()


def generate_all_charts(results):
    """Generate all student performance charts."""

    if not results:
        print("No student data available for charts.")
        return

    plot_student_averages(results)
    plot_grade_distribution(results)
    plot_subject_averages(results)
    plot_marks_distribution(results)

    print("All charts generated successfully!")
