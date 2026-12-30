
import customtkinter as ctk
from tkinter import ttk, messagebox
from database import connect
from datetime import datetime
import sqlite3


def show_exam_slots(parent):

    selected_id = None

    form = ctk.CTkFrame(parent, fg_color="white")
    form.pack(fill="x", padx=30, pady=15)

    ctk.CTkLabel(
        form,
        text="Examination Slot Information",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", padx=20, pady=15)

    slot_id = ctk.CTkEntry(
        form,
        placeholder_text="Enter Slot ID",
        height=40
    )
    slot_id.pack(fill="x", padx=20, pady=8)

    date = ctk.CTkEntry(
        form,
        placeholder_text="Enter Date (YYYY-MM-DD)",
        height=40
    )
    date.pack(fill="x", padx=20, pady=8)

    ctk.CTkLabel(
        form,
        text="Select Exam Time"
    ).pack(anchor="w", padx=20, pady=(10, 0))

    time = ctk.CTkComboBox(
        form,
        values=[
            "09:00 AM - 12:00 PM",
            "02:00 PM - 05:00 PM"
        ],
        state="readonly",
        height=40
    )

    time.pack(fill="x", padx=20, pady=8)
    time.set("09:00 AM - 12:00 PM")

    buttons = ctk.CTkFrame(
        form, fg_color="transparent"
    )
    buttons.pack(pady=15)

    table = ttk.Treeview(
        parent,
        columns=("ID", "Date", "Time"),
        show="headings"
    )

    table.heading("ID", text="Slot ID")
    table.heading("Date", text="Exam Date")
    table.heading("Time", text="Exam Time")

    table.column("ID", width=120)
    table.column("Date", width=180)
    table.column("Time", width=250)

    table.pack(
        fill="both",
        expand=True,
        padx=30,
        pady=15
    )

    def load_slots():

        for row in table.get_children():
            table.delete(row)

        conn = connect()

        rows = conn.execute(
            """SELECT * FROM exam_slots
               ORDER BY date, slot_id"""
        ).fetchall()

        conn.close()

        for row in rows:
            table.insert("", "end", values=row)

    def clear_fields():

        nonlocal selected_id
        selected_id = None

        slot_id.configure(state="normal")
        slot_id.delete(0, "end")
        date.delete(0, "end")
        time.set("09:00 AM - 12:00 PM")

        for item in table.selection():
            table.selection_remove(item)

    def validate_date():

        try:
            value = datetime.strptime(
                date.get().strip(), "%Y-%m-%d"
            )

            return value.strftime("%Y-%m-%d")

        except ValueError:
            messagebox.showwarning(
                "Warning",
                "Enter a valid date in YYYY-MM-DD format."
            )
            return None

    def add_slot():

        sid = slot_id.get().strip()
        exam_date = validate_date()
        exam_time = time.get()

        if not sid or exam_date is None:
            return

        conn = connect()

        try:

            existing = conn.execute(
                """SELECT slot_id FROM exam_slots
                   WHERE date=? AND time=?""",
                (exam_date, exam_time)
            ).fetchone()

            if existing:
                messagebox.showwarning(
                    "Warning",
                    "This date and time already exist."
                )
                return

            conn.execute(
                "INSERT INTO exam_slots VALUES (?, ?, ?)",
                (sid, exam_date, exam_time)
            )

            conn.commit()

            messagebox.showinfo(
                "Success", "Exam slot added successfully!"
            )

            clear_fields()
            load_slots()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error", "Slot ID already exists."
            )

        finally:
            conn.close()

    def update_slot():

        if selected_id is None:
            messagebox.showwarning(
                "Warning", "Please select an exam slot."
            )
            return

        exam_date = validate_date()
        exam_time = time.get()

        if exam_date is None:
            return

        conn = connect()

        existing = conn.execute(
            """SELECT slot_id FROM exam_slots
               WHERE date=? AND time=?
               AND slot_id != ?""",
            (exam_date, exam_time, selected_id)
        ).fetchone()

        if existing:
            conn.close()
            messagebox.showwarning(
                "Warning",
                "This date and time already exist."
            )
            return

        conn.execute(
            """UPDATE exam_slots
               SET date=?, time=?
               WHERE slot_id=?""",
            (exam_date, exam_time, selected_id)
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success", "Exam slot updated successfully!"
        )

        clear_fields()
        load_slots()

    def delete_slot():

        if selected_id is None:
            messagebox.showwarning(
                "Warning", "Please select an exam slot."
            )
            return

        if messagebox.askyesno(
            "Confirm", "Delete this exam slot?"
        ):

            conn = connect()

            conn.execute(
                "DELETE FROM exam_slots WHERE slot_id=?",
                (selected_id,)
            )

            conn.commit()
            conn.close()

            clear_fields()
            load_slots()

    def select_slot(event):

        nonlocal selected_id

        selected = table.selection()

        if selected:

            values = table.item(
                selected[0], "values"
            )

            selected_id = values[0]

            slot_id.configure(state="normal")
            slot_id.delete(0, "end")
            slot_id.insert(0, values[0])
            slot_id.configure(state="disabled")

            date.delete(0, "end")
            date.insert(0, values[1])

            time.set(values[2])

    table.bind("<<TreeviewSelect>>", select_slot)

    button_data = [
        ("Add Slot", "#2563EB", add_slot),
        ("Update", "#D97706", update_slot),
        ("Delete", "#DC2626", delete_slot),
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

    load_slots()
