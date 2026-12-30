
import csv

from src.config import DATA_FILE
from src.database import (
    create_tables,
    add_student,
    get_student
)


def migrate_csv_to_database():
    """Import CSV student records into SQLite."""

    create_tables()

    imported_count = 0
    skipped_count = 0

    try:
        with open(
            DATA_FILE,
            mode="r",
            newline="",
            encoding="utf-8"
        ) as csv_file:

            reader = csv.DictReader(csv_file)

            for row in reader:

                student_id = row["student_id"]
                name = row["name"]

                marks = {
                    "maths": row["maths"],
                    "science": row["science"],
                    "english": row["english"],
                    "ict": row["ict"]
                }

                # Avoid importing duplicate records
                if get_student(student_id):
                    print(
                        f"Skipped existing student: {student_id}"
                    )
                    skipped_count += 1
                    continue

                add_student(
                    student_id,
                    name,
                    marks
                )

                imported_count += 1

                print(f"Imported: {name}")

        print("\n===== MIGRATION SUMMARY =====")
        print(f"Imported: {imported_count}")
        print(f"Skipped: {skipped_count}")
        print("Migration completed!")

    except FileNotFoundError:
        print("CSV file not found!")

    except (KeyError, ValueError) as error:
        print(f"Migration error: {error}")


if __name__ == "__main__":
    migrate_csv_to_database()
