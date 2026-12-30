
import customtkinter as ctk
from tkinter import ttk, messagebox
from database import connect
import sqlite3


def show_enrollments(parent):

    form = ctk.CTkFrame(parent, fg_color="white")
    form.pack(fill="x", padx=30, pady=15)

    ctk.CTkLabel(
        form,
        text="Student Enrollment",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", padx=20, pady=15)

    conn = connect()

    students = conn.execute(
        "SELECT student_id, name FROM students ORDER BY name"
    ).fetchall()

    subjects = conn.execute(
        "SELECT subject_code, subject_name FROM subjects ORDER BY subject_name"
    ).fetchall()

    conn.close()

    student_map = {
        f"{sid} - {name}": sid
        for sid, name in students
    }

    subject_map = {
        f"{code} - {name}": code
        for code, name in subjects
    }

    ctk.CTkLabel(
        form,
        text="Select Student",
        font=("Arial", 15)
    ).pack(anchor="w", padx=20, pady=(10, 5))

    student_menu = ctk.CTkComboBox(
        form,
        values=list(student_map.keys()) or ["No students available"],
        height=40,
        state="readonly"
    )
    student_menu.pack(fill="x", padx=20, pady=5)
    student_menu.set("Select a student")

    ctk.CTkLabel(
        form,
        text="Select Subject",
        font=("Arial", 15)
    ).pack(anchor="w", padx=20, pady=(10, 5))

    subject_menu = ctk.CTkComboBox(
        form,
        values=list(subject_map.keys()) or ["No subjects available"],
        height=40,
        state="readonly"
    )
    subject_menu.pack(fill="x", padx=20, pady=5)
    subject_menu.set("Select a subject")

    buttons = ctk.CTkFrame(
        form, fg_color="transparent"
    )
    buttons.pack(pady=20)

    table = ttk.Treeview(
        parent,
        columns=("ID", "Student", "Code", "Subject"),
        show="headings"
    )

    table.heading("ID", text="Student ID")
    table.heading("Student", text="Student Name")
    table.heading("Code", text="Subject Code")
    table.heading("Subject", text="Subject Name")

    table.column("ID", width=100)
    table.column("Student", width=180)
    table.column("Code", width=100)
    table.column("Subject", width=250)

    table.pack(
        fill="both",
        expand=True,
        padx=30,
        pady=15
    )

    def load_enrollments():
        for row in table.get_children():
            table.delete(row)

        conn = connect()

        rows = conn.execute("""
            SELECT students.student_id,
                   students.name,
                   subjects.subject_code,
                   subjects.subject_name
            FROM enrollments
            JOIN students
            ON enrollments.student_id = students.student_id
            JOIN subjects
            ON enrollments.subject_code = subjects.subject_code
            ORDER BY students.name, subjects.subject_name
        """).fetchall()

        conn.close()

        for row in rows:
            table.insert("", "end", values=row)

    def add_enrollment():

        sid = student_map.get(student_menu.get())
        code = subject_map.get(subject_menu.get())

        if not sid or not code:
            messagebox.showwarning(
                "Warning",
                "Please select a student and subject."
            )
            return

        conn = connect()

        try:
            conn.execute(
                "INSERT INTO enrollments VALUES (?, ?)",
                (sid, code)
            )

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Enrollment added successfully!"
            )

            load_enrollments()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error",
                "Student is already enrolled in this subject."
            )

        finally:
            conn.close()

    def delete_enrollment():

        selected = table.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select an enrollment."
            )
            return

        values = table.item(selected[0], "values")

        if messagebox.askyesno(
            "Confirm",
            "Remove this enrollment?"
        ):
            conn = connect()

            conn.execute("""
                DELETE FROM enrollments
                WHERE student_id=? AND subject_code=?
            """, (values[0], values[2]))

            conn.commit()
            conn.close()

            load_enrollments()

    ctk.CTkButton(
        buttons,
        text="Add Enrollment",
        width=170,
        height=40,
        command=add_enrollment
    ).pack(side="left", padx=10)

    ctk.CTkButton(
        buttons,
        text="Remove Enrollment",
        fg_color="#DC2626",
        width=170,
        height=40,
        command=delete_enrollment
    ).pack(side="left", padx=10)

    load_enrollments()
