
import customtkinter as ctk
from tkinter import ttk, messagebox
from database import connect
import sqlite3


def show_rooms(parent):

    selected_id = None

    form = ctk.CTkFrame(parent, fg_color="white")
    form.pack(fill="x", padx=30, pady=15)

    ctk.CTkLabel(
        form,
        text="Examination Room Information",
        font=("Arial", 22, "bold")
    ).pack(anchor="w", padx=20, pady=15)

    room_id = ctk.CTkEntry(
        form,
        placeholder_text="Enter Room ID",
        height=40
    )
    room_id.pack(fill="x", padx=20, pady=8)

    room_name = ctk.CTkEntry(
        form,
        placeholder_text="Enter Room Name",
        height=40
    )
    room_name.pack(fill="x", padx=20, pady=8)

    capacity = ctk.CTkEntry(
        form,
        placeholder_text="Enter Room Capacity",
        height=40
    )
    capacity.pack(fill="x", padx=20, pady=8)

    buttons = ctk.CTkFrame(
        form, fg_color="transparent"
    )
    buttons.pack(pady=15)

    table = ttk.Treeview(
        parent,
        columns=("ID", "Name", "Capacity"),
        show="headings"
    )

    table.heading("ID", text="Room ID")
    table.heading("Name", text="Room Name")
    table.heading("Capacity", text="Capacity")

    table.column("ID", width=150)
    table.column("Name", width=250)
    table.column("Capacity", width=150)

    table.pack(
        fill="both",
        expand=True,
        padx=30,
        pady=15
    )

    def load_rooms():

        for row in table.get_children():
            table.delete(row)

        conn = connect()

        rows = conn.execute(
            "SELECT * FROM rooms ORDER BY room_id"
        ).fetchall()

        conn.close()

        for row in rows:
            table.insert("", "end", values=row)

    def clear_fields():

        nonlocal selected_id
        selected_id = None

        room_id.configure(state="normal")
        room_id.delete(0, "end")
        room_name.delete(0, "end")
        capacity.delete(0, "end")

        for item in table.selection():
            table.selection_remove(item)

    def validate_capacity():

        try:
            value = int(capacity.get())

            if value <= 0:
                raise ValueError

            return value

        except ValueError:
            messagebox.showwarning(
                "Warning",
                "Capacity must be a positive integer."
            )
            return None

    def add_room():

        rid = room_id.get().strip()
        name = room_name.get().strip()
        cap = validate_capacity()

        if not rid or not name:
            messagebox.showwarning(
                "Warning", "Please fill all fields."
            )
            return

        if cap is None:
            return

        conn = connect()

        try:
            conn.execute(
                "INSERT INTO rooms VALUES (?, ?, ?)",
                (rid, name, cap)
            )

            conn.commit()

            messagebox.showinfo(
                "Success", "Room added successfully!"
            )

            clear_fields()
            load_rooms()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error", "Room ID already exists."
            )

        finally:
            conn.close()

    def update_room():

        if selected_id is None:
            messagebox.showwarning(
                "Warning", "Please select a room."
            )
            return

        name = room_name.get().strip()
        cap = validate_capacity()

        if not name or cap is None:
            return

        conn = connect()

        conn.execute(
            """UPDATE rooms
               SET room_name=?, capacity=?
               WHERE room_id=?""",
            (name, cap, selected_id)
        )

        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Success", "Room updated successfully!"
        )

        clear_fields()
        load_rooms()

    def delete_room():

        if selected_id is None:
            messagebox.showwarning(
                "Warning", "Please select a room."
            )
            return

        if messagebox.askyesno(
            "Confirm", "Delete this room?"
        ):

            conn = connect()

            conn.execute(
                "DELETE FROM rooms WHERE room_id=?",
                (selected_id,)
            )

            conn.commit()
            conn.close()

            clear_fields()
            load_rooms()

    def select_room(event):

        nonlocal selected_id

        selected = table.selection()

        if selected:

            values = table.item(
                selected[0], "values"
            )

            selected_id = values[0]

            room_id.configure(state="normal")
            room_id.delete(0, "end")
            room_id.insert(0, values[0])
            room_id.configure(state="disabled")

            room_name.delete(0, "end")
            room_name.insert(0, values[1])

            capacity.delete(0, "end")
            capacity.insert(0, values[2])

    table.bind("<<TreeviewSelect>>", select_room)

    button_data = [
        ("Add Room", "#2563EB", add_room),
        ("Update", "#D97706", update_room),
        ("Delete", "#DC2626", delete_room),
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

    load_rooms()
