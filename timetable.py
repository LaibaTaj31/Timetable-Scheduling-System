
import customtkinter as ctk

from tkinter import ttk, messagebox

from database import connect
from conflict_graph import build_conflict_graph

from algorithms import (
    greedy_coloring,
    backtracking_coloring,
    validate_coloring
)

from room_allocation import allocate_rooms
from export_timetable import export_excel, export_pdf


def show_timetable(parent):

    generated_algorithm = ""

    body = ctk.CTkScrollableFrame(
        parent,
        fg_color="transparent"
    )

    body.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=5
    )

    ctk.CTkLabel(
        body,
        text="Generate a conflict-free examination schedule",
        font=("Segoe UI", 14),
        text_color="#64748B"
    ).pack(anchor="w", padx=5, pady=(0, 8))

    # Algorithm selection

    control_frame = ctk.CTkFrame(
        body,
        fg_color="white",
        corner_radius=12
    )

    control_frame.pack(
        fill="x",
        padx=5,
        pady=8
    )

    ctk.CTkLabel(
        control_frame,
        text="Scheduling Algorithm",
        font=("Segoe UI", 18, "bold"),
        text_color="#14283F"
    ).pack(anchor="w", padx=20, pady=(12, 5))

    algorithm = ctk.CTkComboBox(
        control_frame,
        values=[
            "Greedy Graph Coloring",
            "Backtracking Algorithm"
        ],
        state="readonly",
        width=280,
        height=38,
        font=("Segoe UI", 13)
    )

    algorithm.pack(
        anchor="w",
        padx=20,
        pady=5
    )

    algorithm.set("Greedy Graph Coloring")

    # Buttons in one row

    button_frame = ctk.CTkFrame(
        control_frame,
        fg_color="transparent"
    )

    button_frame.pack(
        fill="x",
        padx=20,
        pady=(8, 15)
    )

    # Statistics cards

    stats_frame = ctk.CTkFrame(
        body,
        fg_color="transparent"
    )

    stats_frame.pack(
        fill="x",
        padx=5,
        pady=8
    )

    stat_labels = {}

    statistics = [
        ("Total Subjects", "#2563EB"),
        ("Slots Used", "#9333EA"),
        ("Scheduling Conflicts", "#16A34A"),
        ("Execution Time", "#D97706")
    ]

    for index, (title, color) in enumerate(statistics):

        stats_frame.grid_columnconfigure(
            index,
            weight=1,
            uniform="stats"
        )

        card = ctk.CTkFrame(
            stats_frame,
            fg_color="white",
            corner_radius=12
        )

        card.grid(
            row=0,
            column=index,
            sticky="nsew",
            padx=5,
            pady=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 12),
            text_color="#64748B"
        ).pack(pady=(10, 3))

        value_label = ctk.CTkLabel(
            card,
            text="--",
            font=("Segoe UI", 25, "bold"),
            text_color=color
        )

        value_label.pack(pady=(0, 10))

        stat_labels[title] = value_label

    # Status message

    status = ctk.CTkLabel(
        body,
        text="Select an algorithm and generate timetable.",
        font=("Segoe UI", 13),
        text_color="#64748B",
        wraplength=700,
        justify="left"
    )

    status.pack(
        anchor="w",
        padx=10,
        pady=8
    )

    # Timetable section

    table_frame = ctk.CTkFrame(
        body,
        fg_color="white",
        corner_radius=12
    )

    table_frame.pack(
        fill="x",
        padx=5,
        pady=(5, 15)
    )

    ctk.CTkLabel(
        table_frame,
        text="Generated Examination Timetable",
        font=("Segoe UI", 18, "bold"),
        text_color="#14283F"
    ).pack(
        anchor="w",
        padx=15,
        pady=(12, 8)
    )

    table_container = ctk.CTkFrame(
        table_frame,
        fg_color="transparent"
    )

    table_container.pack(
        fill="both",
        expand=True,
        padx=12,
        pady=(0, 12)
    )

    table_container.grid_columnconfigure(
        0,
        weight=1
    )

    table_container.grid_rowconfigure(
        0,
        weight=1
    )

    columns = (
        "Code",
        "Subject",
        "Date",
        "Time",
        "Room",
        "Students"
    )

    table = ttk.Treeview(
        table_container,
        columns=columns,
        show="headings",
        height=7
    )

    headings = [
        ("Code", "Subject Code", 110),
        ("Subject", "Subject Name", 210),
        ("Date", "Exam Date", 110),
        ("Time", "Exam Time", 180),
        ("Room", "Room", 80),
        ("Students", "Students", 80)
    ]

    for column, heading, width in headings:

        table.heading(
            column,
            text=heading
        )

        table.column(
            column,
            width=width,
            minwidth=width,
            anchor="center"
        )

    # Vertical scrollbar

    vertical_scroll = ttk.Scrollbar(
        table_container,
        orient="vertical",
        command=table.yview
    )

    # Horizontal scrollbar

    horizontal_scroll = ttk.Scrollbar(
        table_container,
        orient="horizontal",
        command=table.xview
    )

    table.configure(
        yscrollcommand=vertical_scroll.set,
        xscrollcommand=horizontal_scroll.set
    )

    table.grid(
        row=0,
        column=0,
        sticky="nsew"
    )

    vertical_scroll.grid(
        row=0,
        column=1,
        sticky="ns"
    )

    horizontal_scroll.grid(
        row=1,
        column=0,
        sticky="ew"
    )

    # Alternate table row colors

    table.tag_configure(
        "even",
        background="#F1F5F9"
    )

    table.tag_configure(
        "odd",
        background="#FFFFFF"
    )

    # Generate timetable

    def generate_timetable():

        nonlocal generated_algorithm

        generated_algorithm = ""

        excel_button.configure(state="disabled")
        pdf_button.configure(state="disabled")

        for item in table.get_children():
            table.delete(item)

        for label in stat_labels.values():
            label.configure(text="--")

        status.configure(
            text="Generating timetable...",
            text_color="#64748B"
        )

        def show_error(text):

            status.configure(
                text=text,
                text_color="#DC2626"
            )

            messagebox.showwarning(
                "Scheduling Error",
                text
            )

        graph = build_conflict_graph()

        conn = connect()

        try:

            slots = conn.execute("""
                SELECT slot_id, date, time
                FROM exam_slots
                ORDER BY date,
                    CASE
                        WHEN time LIKE '%09:00 AM%'
                        THEN 0
                        ELSE 1
                    END,
                    slot_id
            """).fetchall()

            room_count = conn.execute(
                "SELECT COUNT(*) FROM rooms"
            ).fetchone()[0]

        finally:

            conn.close()

        if graph.number_of_nodes() == 0:

            show_error(
                "Please add subjects first."
            )

            return

        if not slots:

            show_error(
                "Please add exam slots first."
            )

            return

        if room_count == 0:

            show_error(
                "Please add examination rooms."
            )

            return

        selected_algorithm = algorithm.get()

        # Execute selected algorithm

        if selected_algorithm == "Greedy Graph Coloring":

            result = greedy_coloring(graph)

        else:

            result = backtracking_coloring(
                graph,
                len(slots)
            )

            if not result["success"]:

                show_error(
                    "No valid schedule found."
                )

                return

        coloring = result["coloring"]

        # Validate scheduling

        if result["slots_used"] > len(slots):

            show_error(
                "Not enough examination slots."
            )

            return

        if not validate_coloring(graph, coloring):

            show_error(
                "Invalid subject coloring."
            )

            return

        # Room allocation

        rooms = allocate_rooms(coloring)

        unallocated = [
            subject
            for subject in coloring
            if rooms.get(subject) is None
        ]

        if unallocated:

            show_error(
                "Room allocation failed for: "
                + ", ".join(unallocated)
            )

            return

        # Sort timetable by exam slot

        sorted_subjects = sorted(
            coloring,
            key=lambda subject: (
                coloring[subject],
                subject
            )
        )

        # Insert timetable records

        for index, subject in enumerate(sorted_subjects):

            color = coloring[subject]

            slot_id, date, time = slots[color]

            room = rooms[subject]

            subject_name = graph.nodes[subject].get(
                "name",
                subject
            )

            tag = "even" if index % 2 == 0 else "odd"

            table.insert(
                "",
                "end",
                values=(
                    subject,
                    subject_name,
                    date,
                    time,
                    room["room_name"],
                    room["students"]
                ),
                tags=(tag,)
            )

        # Update statistics

        stat_labels["Total Subjects"].configure(
            text=str(graph.number_of_nodes())
        )

        stat_labels["Slots Used"].configure(
            text=str(result["slots_used"])
        )

        stat_labels["Scheduling Conflicts"].configure(
            text="0"
        )

        stat_labels["Execution Time"].configure(
            text=f'{result["execution_time"]:.4f} ms'
        )

        generated_algorithm = selected_algorithm

        status.configure(
            text="Conflict-free timetable generated successfully!",
            text_color="#16A34A"
        )

        excel_button.configure(state="normal")
        pdf_button.configure(state="normal")

    # Generate button

    generate_button = ctk.CTkButton(
        button_frame,
        text="Generate Timetable",
        width=200,
        height=40,
        fg_color="#2563EB",
        hover_color="#1D4ED8",
        font=("Segoe UI", 14, "bold"),
        command=generate_timetable
    )

    generate_button.pack(
        side="left",
        padx=(0, 10)
    )

    # Excel export button

    excel_button = ctk.CTkButton(
        button_frame,
        text="Export to Excel",
        width=155,
        height=40,
        fg_color="#15803D",
        hover_color="#166534",
        font=("Segoe UI", 13, "bold"),
        state="disabled",
        command=lambda: export_excel(
            table,
            generated_algorithm
        )
    )

    excel_button.pack(
        side="left",
        padx=5
    )

    # PDF export button

    pdf_button = ctk.CTkButton(
        button_frame,
        text="Export to PDF",
        width=155,
        height=40,
        fg_color="#DC2626",
        hover_color="#B91C1C",
        font=("Segoe UI", 13, "bold"),
        state="disabled",
        command=lambda: export_pdf(
            table,
            generated_algorithm
        )
    )

    pdf_button.pack(
        side="left",
        padx=5
    )
