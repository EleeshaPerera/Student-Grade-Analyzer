import sqlite3
from src.config import (
    DATABASE_FILE,
    SUBJECTS,
    MIN_MARK,
    MAX_MARK
)


def get_connection():
    """Create and return a database connection."""

    connection = sqlite3.connect(DATABASE_FILE)

    # Enable foreign key support
    connection.execute("PRAGMA foreign_keys = ON")

    # Return rows as dictionary-like objects
    connection.row_factory = sqlite3.Row

    return connection


def create_tables():
    """Create students and marks tables."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                name TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS marks (
                student_id TEXT PRIMARY KEY,
                maths REAL NOT NULL,
                science REAL NOT NULL,
                english REAL NOT NULL,
                ict REAL NOT NULL,

                FOREIGN KEY (student_id)
                REFERENCES students(student_id)
                ON DELETE CASCADE
            )
        """)

        connection.commit()

        print("Database tables created successfully!")

    finally:
        connection.close()


def validate_student_data(student_id, name, marks):
    """Validate student information before saving."""

    if not student_id or not student_id.strip():
        raise ValueError("Student ID cannot be empty.")

    if not name or not name.strip():
        raise ValueError("Student name cannot be empty.")

    if not isinstance(marks, dict):
        raise ValueError("Marks must be provided as a dictionary.")

    for subject in SUBJECTS:

        if subject not in marks:
            raise ValueError(f"Missing mark for {subject}.")

        try:
            mark = float(marks[subject])
        except (ValueError, TypeError):
            raise ValueError(f"Invalid mark for {subject}.")

        if not MIN_MARK <= mark <= MAX_MARK:
            raise ValueError(
                f"{subject} mark must be between "
                f"{MIN_MARK} and {MAX_MARK}."
            )


def add_student(student_id, name, marks):
    """Add a new student and their marks."""

    validate_student_data(student_id, name, marks)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO students (student_id, name)
            VALUES (?, ?)
            """,
            (student_id.strip(), name.strip())
        )

        cursor.execute(
            """
            INSERT INTO marks (
                student_id, maths, science, english, ict
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                student_id.strip(),
                *[float(marks[subject]) for subject in SUBJECTS]
            )
        )

        connection.commit()

        return True

    except sqlite3.IntegrityError:
        connection.rollback()
        raise ValueError(
            f"Student ID {student_id} already exists."
        )

    finally:
        connection.close()


def get_all_students():
    """Retrieve all students with their marks."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                students.student_id,
                students.name,
                marks.maths,
                marks.science,
                marks.english,
                marks.ict
            FROM students
            INNER JOIN marks
            ON students.student_id = marks.student_id
            ORDER BY students.student_id
        """)

        rows = cursor.fetchall()

        students = []

        for row in rows:

            student = {
                "id": row["student_id"],
                "name": row["name"],
                "marks": {
                    subject: row[subject]
                    for subject in SUBJECTS
                }
            }

            students.append(student)

        return students

    finally:
        connection.close()


def get_student(student_id):
    """Retrieve one student using their ID."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                students.student_id,
                students.name,
                marks.maths,
                marks.science,
                marks.english,
                marks.ict
            FROM students
            INNER JOIN marks
            ON students.student_id = marks.student_id
            WHERE students.student_id = ?
        """, (student_id,))

        row = cursor.fetchone()

        if row is None:
            return None

        return {
            "id": row["student_id"],
            "name": row["name"],
            "marks": {
                subject: row[subject]
                for subject in SUBJECTS
            }
        }

    finally:
        connection.close()


def update_student(student_id, name, marks):
    """Update an existing student's information."""

    validate_student_data(student_id, name, marks)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE students
            SET name = ?
            WHERE student_id = ?
        """, (name.strip(), student_id))

        if cursor.rowcount == 0:
            raise ValueError("Student not found.")

        cursor.execute("""
            UPDATE marks
            SET maths = ?,
                science = ?,
                english = ?,
                ict = ?
            WHERE student_id = ?
        """, (
            *[float(marks[subject]) for subject in SUBJECTS],
            student_id
        ))

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def delete_student(student_id):
    """Delete a student and their marks."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM students
            WHERE student_id = ?
        """, (student_id,))

        if cursor.rowcount == 0:
            return False

        # The related marks row is deleted automatically
        # because ON DELETE CASCADE is enabled.
        connection.commit()

        return True

    finally:
        connection.close()