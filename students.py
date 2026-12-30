
import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
from database import connect


def show_students(parent):

    selected_id = None

    form = ctk.CTkFrame(
        parent,
        fg_color="white",
        corner_radius=12
    )
    form.pack(fill="x", padx=30, pady=15)

    ctk.CTkLabel(
        form,
        text="Student Information",
        font=("Arial", 22, "bold"),
        text_color="#14283F"
    ).pack(anchor="w", padx=20, pady=15)

    student_id = ctk.CTkEntry(
        form,
        placeholder_text="Enter Student ID",
        height=40
    )
    student_id.pack(fill="x", padx=20, pady=8)

    student_name = ctk.CTkEntry(
        form,
        placeholder_text="Enter Student Name",
        height=40
    )
    student_name.pack(fill="x", padx=20, pady=8)

    buttons = ctk.CTkFrame(
        form,
        fg_color="transparent"
    )
    buttons.pack(fill="x", padx=15, pady=15)

    search = ctk.CTkEntry(
        parent,
        placeholder_text="Search by ID or Name",
        height=40
    )
    search.pack(fill="x", padx=30, pady=10)

    table_frame = ctk.CTkFrame(
        parent,
        fg_color="white",
        corner_radius=10
    )
    table_frame.pack(
        fill="both",
        expand=True,
        padx=30,
        pady=15
    )

    style = ttk.Style()
    style.configure(
        "Treeview",
        rowheight=32,
        font=("Arial", 11)
    )
    style.configure(
        "Treeview.Heading",
        font=("Arial", 12, "bold")
    )

    table = ttk.Treeview(
        table_frame,
        columns=("ID", "Name"),
        show="headings"
    )

    table.heading("ID", text="Student ID")
    table.heading("Name", text="Student Name")

    table.column("ID", width=200)
    table.column("Name", width=350)

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=table.yview
    )
    table.configure(yscrollcommand=scrollbar.set)

    scrollbar.pack(side="right", fill="y")
    table.pack(fill="both", expand=True, padx=10, pady=10)

    def load_students():
        for row in table.get_children():
            table.delete(row)

        keyword = "%" + search.get().strip() + "%"

        conn = connect()
        rows = conn.execute("""
            SELECT student_id, name
            FROM students
            WHERE student_id LIKE ?
               OR name LIKE ?
            ORDER BY student_id
        """, (keyword, keyword)).fetchall()
        conn.close()

        for row in rows:
            table.insert("", "end", values=row)

    def clear_fields():
        nonlocal selected_id

        selected_id = None
        student_id.configure(state="normal")
        student_id.delete(0, "end")
        student_name.delete(0, "end")

        for item in table.selection():
            table.selection_remove(item)

    def add_student():
        sid = student_id.get().strip()
        name = student_name.get().strip()

        if not sid or not name:
            messagebox.showwarning(
                "Warning",
                "Please fill all fields."
            )
            return

        conn = connect()

        try:
            conn.execute(
                "INSERT INTO students VALUES (?, ?)",
                (sid, name)
            )
            conn.commit()

            messagebox.showinfo(
                "Success",
                "Student added successfully!"
            )

            clear_fields()
            load_students()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error",
                "Student ID already exists."
            )

        finally:
            conn.close()

    def update_student():
        name = student_name.get().strip()

        if selected_id is None or not name:
            messagebox.showwarning(
                "Warning",
                "Select a student and enter a name."
            )
            return

        conn = connect()
        conn.execute(
            "UPDATE students SET name=? WHERE student_id=?",
            (name, selected_id)
        )
        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success",
            "Student updated successfully!"
        )

        clear_fields()
        load_students()

    def delete_student():
        if selected_id is None:
            messagebox.showwarning(
                "Warning",
                "Please select a student."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Delete this student and their enrollments?"
        )

        if confirm:
            conn = connect()
            conn.execute(
                "DELETE FROM students WHERE student_id=?",
                (selected_id,)
            )
            conn.commit()
            conn.close()

            clear_fields()
            load_students()

    def select_student(event):
        nonlocal selected_id

        selected = table.selection()

        if selected:
            values = table.item(selected[0], "values")
            selected_id = values[0]

            student_id.configure(state="normal")
            student_id.delete(0, "end")
            student_id.insert(0, values[0])
            student_id.configure(state="disabled")

            student_name.delete(0, "end")
            student_name.insert(0, values[1])

    table.bind("<<TreeviewSelect>>", select_student)
    search.bind("<KeyRelease>", lambda event: load_students())

    button_data = [
        ("Add Student", "#2563EB", add_student),
        ("Update", "#D97706", update_student),
        ("Delete", "#DC2626", delete_student),
        ("Clear", "#64748B", clear_fields)
    ]

    for text, color, action in button_data:
        ctk.CTkButton(
            buttons,
            text=text,
            fg_color=color,
            height=38,
            width=120,
            command=action
        ).pack(side="left", padx=5)

    load_students()
