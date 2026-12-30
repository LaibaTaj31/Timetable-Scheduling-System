
import customtkinter as ctk
from tkinter import ttk, messagebox
from database import connect
import sqlite3


def show_subjects(parent):

    selected_code = None

    form = ctk.CTkFrame(parent, fg_color="white")
    form.pack(fill="x", padx=30, pady=15)

    ctk.CTkLabel(
        form,
        text="Subject Information",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", padx=20, pady=15)

    code = ctk.CTkEntry(
        form,
        placeholder_text="Enter Subject Code",
        height=40
    )
    code.pack(fill="x", padx=20, pady=8)

    name = ctk.CTkEntry(
        form,
        placeholder_text="Enter Subject Name",
        height=40
    )
    name.pack(fill="x", padx=20, pady=8)

    buttons = ctk.CTkFrame(form, fg_color="transparent")
    buttons.pack(pady=15)

    search = ctk.CTkEntry(
        parent,
        placeholder_text="Search Subject",
        height=40
    )
    search.pack(fill="x", padx=30, pady=10)

    table = ttk.Treeview(
        parent,
        columns=("Code", "Name"),
        show="headings"
    )

    table.heading("Code", text="Subject Code")
    table.heading("Name", text="Subject Name")

    table.column("Code", width=180)
    table.column("Name", width=400)

    table.pack(
        fill="both",
        expand=True,
        padx=30,
        pady=15
    )

    def load_subjects():
        for row in table.get_children():
            table.delete(row)

        keyword = "%" + search.get().strip() + "%"

        conn = connect()

        rows = conn.execute("""
            SELECT subject_code, subject_name
            FROM subjects
            WHERE subject_code LIKE ?
            OR subject_name LIKE ?
            ORDER BY subject_code
        """, (keyword, keyword)).fetchall()

        conn.close()

        for row in rows:
            table.insert("", "end", values=row)

    def clear_fields():
        nonlocal selected_code

        selected_code = None
        code.configure(state="normal")
        code.delete(0, "end")
        name.delete(0, "end")

        for item in table.selection():
            table.selection_remove(item)

    def add_subject():
        subject_code = code.get().strip()
        subject_name = name.get().strip()

        if not subject_code or not subject_name:
            messagebox.showwarning(
                "Warning", "Please fill all fields."
            )
            return

        conn = connect()

        try:
            conn.execute(
                "INSERT INTO subjects VALUES (?, ?)",
                (subject_code, subject_name)
            )
            conn.commit()

            messagebox.showinfo(
                "Success", "Subject added successfully!"
            )

            clear_fields()
            load_subjects()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error", "Subject code already exists."
            )

        finally:
            conn.close()

    def update_subject():
        subject_name = name.get().strip()

        if selected_code is None or not subject_name:
            messagebox.showwarning(
                "Warning", "Select a subject and enter its name."
            )
            return

        conn = connect()

        conn.execute(
            "UPDATE subjects SET subject_name=? WHERE subject_code=?",
            (subject_name, selected_code)
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success", "Subject updated successfully!"
        )

        clear_fields()
        load_subjects()

    def delete_subject():
        if selected_code is None:
            messagebox.showwarning(
                "Warning", "Please select a subject."
            )
            return

        if messagebox.askyesno(
            "Confirm",
            "Delete this subject and its enrollments?"
        ):
            conn = connect()

            conn.execute(
                "DELETE FROM subjects WHERE subject_code=?",
                (selected_code,)
            )

            conn.commit()
            conn.close()

            clear_fields()
            load_subjects()

    def select_subject(event):
        nonlocal selected_code

        selected = table.selection()

        if selected:
            values = table.item(selected[0], "values")
            selected_code = values[0]

            code.configure(state="normal")
            code.delete(0, "end")
            code.insert(0, values[0])
            code.configure(state="disabled")

            name.delete(0, "end")
            name.insert(0, values[1])

    table.bind("<<TreeviewSelect>>", select_subject)

    search.bind(
        "<KeyRelease>",
        lambda event: load_subjects()
    )

    button_data = [
        ("Add Subject", "#2563EB", add_subject),
        ("Update", "#D97706", update_subject),
        ("Delete", "#DC2626", delete_subject),
        ("Clear", "#64748B", clear_fields)
    ]

    for text, color, action in button_data:
        ctk.CTkButton(
            buttons,
            text=text,
            fg_color=color,
            width=120,
            height=38,
            command=action
        ).pack(side="left", padx=5)

    load_subjects()
