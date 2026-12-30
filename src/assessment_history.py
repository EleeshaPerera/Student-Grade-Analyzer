
import sqlite3

from src.config import DATABASE_FILE, SUBJECTS, MIN_MARK, MAX_MARK


def get_history_connection():
    """Create a connection to the existing SQLite database."""

    connection = sqlite3.connect(DATABASE_FILE)

    connection.execute("PRAGMA foreign_keys = ON")

    connection.row_factory = sqlite3.Row

    return connection


def create_history_table():
    """Create a table to store historical assessment marks."""

    connection = get_history_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS assessment_history (
                assessment_id INTEGER PRIMARY KEY AUTOINCREMENT,

                student_id TEXT NOT NULL,

                assessment_name TEXT NOT NULL,

                assessment_date TEXT NOT NULL,

                maths REAL NOT NULL,
                science REAL NOT NULL,
                english REAL NOT NULL,
                ict REAL NOT NULL,

                FOREIGN KEY (student_id)
                    REFERENCES students(student_id)
                    ON DELETE CASCADE,

                UNIQUE (student_id, assessment_name)
            )
        """)

        connection.commit()

    finally:
        connection.close()


def validate_assessment(student_id, assessment_name, assessment_date, marks):
    """Validate assessment details before saving."""

    if not student_id:
        raise ValueError("Please select a student.")

    if not assessment_name.strip():
        raise ValueError("Assessment name is required.")

    if not assessment_date:
        raise ValueError("Assessment date is required.")

    for subject in SUBJECTS:

        if subject not in marks:
            raise ValueError(
                f"Missing marks for {subject}."
            )

        mark = marks[subject]

        if mark is None:
            raise ValueError(
                f"Marks for {subject} cannot be empty."
            )

        if not MIN_MARK <= mark <= MAX_MARK:
            raise ValueError(
                f"{subject.title()} marks must be between "
                f"{MIN_MARK} and {MAX_MARK}."
            )


def add_assessment(student_id, assessment_name, assessment_date, marks):
    """Save a student's assessment results."""

    validate_assessment(
        student_id,
        assessment_name,
        assessment_date,
        marks
    )

    connection = get_history_connection()

    try:

        connection.execute("""
            INSERT INTO assessment_history (
                student_id,
                assessment_name,
                assessment_date,
                maths,
                science,
                english,
                ict
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            student_id,
            assessment_name.strip(),
            str(assessment_date),
            marks["maths"],
            marks["science"],
            marks["english"],
            marks["ict"]
        ))

        connection.commit()

    except sqlite3.IntegrityError as error:

        raise ValueError(
            "This assessment name already exists for this student, "
            "or the selected student does not exist."
        ) from error

    finally:
        connection.close()


def get_student_assessments(student_id):
    """Get all historical assessments for one student."""

    connection = get_history_connection()

    try:

        rows = connection.execute("""
            SELECT *
            FROM assessment_history
            WHERE student_id = ?
            ORDER BY assessment_date ASC, assessment_id ASC
        """, (student_id,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_all_assessments():
    """Get historical assessment records for all students."""

    connection = get_history_connection()

    try:

        rows = connection.execute("""
            SELECT
                h.*,
                s.name AS student_name
            FROM assessment_history h
            JOIN students s
                ON h.student_id = s.student_id
            ORDER BY
                h.assessment_date ASC,
                h.assessment_id ASC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
