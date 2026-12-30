import pandas as pd
import streamlit as st

from src.database import (
    add_student,
    get_all_students,
    get_student,
    update_student,
    delete_student,
)
from src.config import SUBJECTS, MIN_MARK, MAX_MARK


# ==================================================
# 1. PROFESSIONAL PAGE STYLING
# ==================================================

def _apply_student_management_styles():
    """Apply consistent styling to the Student Management page."""

    st.markdown(
        """
        <style>
        .sm-page-intro {
            color: #64748B;
            font-size: 0.96rem;
            margin-top: -0.35rem;
            margin-bottom: 1.2rem;
        }


        .sm-stat-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 13px;
            padding: 1rem 1.1rem;
            box-shadow: 0 3px 12px rgba(15, 23, 42, 0.045);
        }

        .sm-stat-label {
            color: #64748B;
            font-size: 0.82rem;
            font-weight: 600;
        }

        .sm-stat-value {
            color: #172554;
            font-size: 1.55rem;
            font-weight: 750;
            margin-top: 0.2rem;
        }

        div[data-testid="stForm"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1.1rem 1.2rem 0.9rem 1.2rem;
        }

        div[data-testid="stTabs"] button {
            font-weight: 600;
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            overflow: hidden;
        }

        div[data-testid="stAlert"] {
            border-radius: 10px;
        }

        .sm-danger-note {
            background: #FFF7F7;
            border: 1px solid #FECACA;
            border-left: 4px solid #EF4444;
            border-radius: 10px;
            padding: 0.8rem 1rem;
            color: #991B1B;
            font-size: 0.9rem;
            margin: 0.7rem 0 1rem 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ==================================================
# 2. ICON AND SECTION HELPERS
# ==================================================

_MATERIAL_ICONS = {
    "add": "person_add",
    "students": "groups",
    "edit": "edit",
    "delete": "delete",
    "search": "search",
    "download": "download",
    "book": "menu_book",
}


def _section_heading(title, description="", icon="students"):
    """Render a section heading using Streamlit's native Material Symbols."""
    material_icon = _MATERIAL_ICONS.get(icon, "groups")
    st.markdown(f"### :material/{material_icon}:  {title}")
    if description:
        st.caption(description)


# ==================================================
# 3. HELPER FUNCTION - CONVERT DATABASE DATA
# ==================================================

def students_to_dataframe(students):
    """Convert student records returned by the database into a DataFrame."""

    records = []

    for student in students:
        record = {
            "Student ID": student["id"],
            "Name": student["name"],
        }

        for subject in SUBJECTS:
            record[subject.capitalize()] = student["marks"][subject]

        records.append(record)

    return pd.DataFrame(records)


# ==================================================
# 4. ADD STUDENT
# ==================================================

def add_student_page():
    _section_heading(
        "Add a new student",
        "Enter the student's identification details and subject marks.",
        "add",
    )

    with st.form("add_student_form", clear_on_submit=False):
        st.markdown("**Student information**")

        student_id = st.text_input(
            "Student ID",
            placeholder="Example: S011",
        )

        name = st.text_input(
            "Student name",
            placeholder="Enter the student's full name",
        )

        st.markdown("---")
        st.markdown("**Subject marks**")

        columns = st.columns(2)
        marks = {}

        for index, subject in enumerate(SUBJECTS):
            with columns[index % 2]:
                marks[subject] = st.number_input(
                    subject.capitalize(),
                    min_value=float(MIN_MARK),
                    max_value=float(MAX_MARK),
                    value=50.0,
                    step=1.0,
                    key=f"add_{subject}",
                    help=f"Enter a mark between {MIN_MARK} and {MAX_MARK}.",
                )

        submitted = st.form_submit_button(
            "Add student",
            use_container_width=True,
            type="primary",
        )

        if submitted:
            if not student_id.strip():
                st.error("Please enter a Student ID.")
            elif not name.strip():
                st.error("Please enter the student's name.")
            else:
                try:
                    add_student(student_id.strip(), name.strip(), marks)
                    st.success(
                        f"Student {student_id.strip()} was added successfully."
                    )
                    st.rerun()

                except ValueError as error:
                    st.error(str(error))

                except Exception as error:
                    st.error(f"Unable to add student: {error}")


# ==================================================
# 5. VIEW STUDENTS
# ==================================================

def view_students_page():
    _section_heading(
        "Student directory",
        "Search, review and export the student records stored in your database.",
        "students",
    )

    students = get_all_students()

    if not students:
        st.info("No student records are available yet.")
        return

    df = students_to_dataframe(students)

    total_students = len(df)
    subject_columns = [subject.capitalize() for subject in SUBJECTS]
    complete_records = (
        df[subject_columns].notna().all(axis=1).sum()
        if subject_columns
        else 0
    )

    metric_col1, metric_col2 = st.columns(2)

    with metric_col1:
        st.metric("Registered students", total_students)

    with metric_col2:
        st.metric("Complete mark records", int(complete_records))

    st.markdown("")

    search_col, export_col = st.columns([3, 1])

    with search_col:
        search_query = st.text_input(
            "Search students",
            placeholder="Search by Student ID or student name",
            key="student_directory_search",
        )

    if search_query.strip():
        query = search_query.strip()

        filtered_df = df[
            df["Student ID"].astype(str).str.contains(
                query, case=False, na=False
            )
            | df["Name"].astype(str).str.contains(
                query, case=False, na=False
            )
        ]
    else:
        filtered_df = df

    st.caption(
        f"Showing {len(filtered_df)} of {total_students} registered student(s)."
    )

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
    )

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    with export_col:
        st.markdown("<div style='height: 1.75rem'></div>", unsafe_allow_html=True)
        st.download_button(
            label="Export CSV",
            data=csv_data,
            file_name="student_records.csv",
            mime="text/csv",
            use_container_width=True,
        )


# ==================================================
# 6. UPDATE STUDENT
# ==================================================

def update_student_page():
    _section_heading(
        "Update student information",
        "Select a student and edit their name or subject marks.",
        "edit",
    )

    students = get_all_students()

    if not students:
        st.info("There are no student records available to update.")
        return

    student_ids = [student["id"] for student in students]

    selected_id = st.selectbox(
        "Select student",
        student_ids,
        key="update_student_selection",
    )

    student = get_student(selected_id)

    if student is None:
        st.error("The selected student could not be found.")
        return

    st.caption(f"Editing student record: {selected_id}")

    with st.form("update_student_form"):
        name = st.text_input(
            "Student name",
            value=student["name"],
        )

        st.markdown("---")
        st.markdown("**Update subject marks**")

        columns = st.columns(2)
        marks = {}

        for index, subject in enumerate(SUBJECTS):
            with columns[index % 2]:
                current_mark = student["marks"][subject]

                marks[subject] = st.number_input(
                    subject.capitalize(),
                    min_value=float(MIN_MARK),
                    max_value=float(MAX_MARK),
                    value=float(current_mark),
                    step=1.0,
                    key=f"update_{subject}",
                )

        submitted = st.form_submit_button(
            "Save changes",
            use_container_width=True,
            type="primary",
        )

        if submitted:
            try:
                update_student(selected_id, name.strip(), marks)
                st.success(
                    f"Student {selected_id} was updated successfully."
                )
                st.rerun()

            except ValueError as error:
                st.error(str(error))

            except Exception as error:
                st.error(f"Unable to update student: {error}")


# ==================================================
# 7. DELETE STUDENT
# ==================================================

def delete_student_page():
    _section_heading(
        "Remove a student",
        "Delete a student record after carefully checking the selection.",
        "delete",
    )

    students = get_all_students()

    if not students:
        st.info("There are no student records available to delete.")
        return

    student_options = {
        f"{student['id']} — {student['name']}": student["id"]
        for student in students
    }

    selected_label = st.selectbox(
        "Select student to remove",
        list(student_options.keys()),
        key="delete_student_selection",
    )

    selected_id = student_options[selected_label]

    st.markdown(
        """
        <div class="sm-danger-note">
            <strong>Important:</strong> Deleting this student will also remove
            the associated subject marks from the database.
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("delete_student_form"):
        confirm = st.checkbox(
            "I understand and confirm that I want to delete this student."
        )

        submitted = st.form_submit_button(
            "Delete student",
            use_container_width=True,
            type="primary",
        )

        if submitted:
            if not confirm:
                st.error("Please confirm the deletion before continuing.")
            else:
                try:
                    deleted = delete_student(selected_id)

                    if deleted:
                        st.success(
                            f"Student {selected_id} was deleted successfully."
                        )
                        st.rerun()
                    else:
                        st.error("The selected student was not found.")

                except Exception as error:
                    st.error(f"Unable to delete student: {error}")


# ==================================================
# 8. MAIN STUDENT MANAGEMENT PAGE
# ==================================================

def render_student_management():
    """Render the complete Student Management interface."""

    _apply_student_management_styles()

    st.markdown("# :material/groups: Student Management")
    st.markdown(
        '<p class="sm-page-intro">'
        "Manage student profiles, academic marks and stored records."
        "</p>",
        unsafe_allow_html=True,
    )

    students = get_all_students()
    st.caption(f"{len(students)} student record(s) currently registered.")

    add_tab, view_tab, update_tab, delete_tab = st.tabs(
        [
            "Add student",
            "View students",
            "Update student",
            "Delete student",
        ]
    )

    with add_tab:
        add_student_page()

    with view_tab:
        view_students_page()

    with update_tab:
        update_student_page()

    with delete_tab:
        delete_student_page()
