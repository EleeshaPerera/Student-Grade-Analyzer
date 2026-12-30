
import os

# Project root directory
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# Existing configurations
PASS_MARK = 35

MIN_MARK = 0
MAX_MARK = 100

SUBJECTS = [
    "maths",
    "science",
    "english",
    "ict"
]

GRADE_CRITERIA = {
    "A": 75,
    "B": 65,
    "C": 50,
    "S": 35,
    "F": 0
}

# Data files
DATA_FILE = os.path.join(
    BASE_DIR,
    "data",
    "students.csv"
)

DATABASE_FILE = os.path.join(
    BASE_DIR,
    "data",
    "student_database.db"
)

# Report configurations
REPORT_FOLDER = os.path.join(
    BASE_DIR,
    "reports"
)

CSV_REPORT_FILE = os.path.join(
    REPORT_FOLDER,
    "student_report.csv"
)
PDF_REPORT_FOLDER = os.path.join(
    REPORT_FOLDER,
    "pdf"
)

APP_NAME = "Student Grade Analyzer"
