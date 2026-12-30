
import time
import customtkinter as ctk
import networkx as nx
import matplotlib.pyplot as plt

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.lines import Line2D
from tkinter import ttk, messagebox, TclError

from database import connect

from algorithms import (
    greedy_coloring,
    backtracking_coloring,
    validate_coloring
)


PALETTE = [
    "#2563EB",
    "#DC2626",
    "#16A34A",
    "#9333EA",
    "#D97706",
    "#0891B2",
    "#DB2777",
    "#475569"
]


GREEDY = "Greedy Graph Coloring"
BACKTRACKING = "Backtracking Algorithm"
ORIGINAL = "Original Conflict Graph"


PSEUDOCODE = {
    GREEDY: [
        "Sort vertices by descending degree",
        "Collect colors used by neighbors",
        "Skip occupied colors",
        "Assign smallest available color",
        "Return coloring"
    ],

    BACKTRACKING: [
        "Try available number of colors",
        "Select vertex and try a color",
        "Reject conflicting colors",
        "Assign safe color and recurse",
        "Undo assignment if recursion fails",
        "Increase number of colors",
        "Return solution or failure"
    ]
}


# Build conflict graph

def build_conflict_graph():

    graph = nx.Graph()
    conn = connect()

    try:

        subjects = conn.execute("""
            SELECT subject_code, subject_name
            FROM subjects
        """).fetchall()

        for code, name in subjects:
            graph.add_node(code, name=name)

        conflicts = conn.execute("""
            SELECT
                e1.subject_code,
                e2.subject_code,
                COUNT(DISTINCT e1.student_id)
            FROM enrollments e1
            JOIN enrollments e2
                ON e1.student_id = e2.student_id
            WHERE e1.subject_code < e2.subject_code
            GROUP BY e1.subject_code, e2.subject_code
        """).fetchall()

        for subject1, subject2, count in conflicts:

            graph.add_edge(
                subject1,
                subject2,
                weight=count
            )

    finally:
        conn.close()

    return graph


# Conflict Graph GUI

def show_conflict_graph(parent):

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

    controls = ctk.CTkFrame(
        body,
        fg_color="white"
    )

    controls.pack(fill="x", pady=8)

    algorithm = ctk.CTkComboBox(
        controls,
        values=[
            ORIGINAL,
            GREEDY,
            BACKTRACKING
        ],
        width=280,
        height=38,
        state="readonly"
    )

    algorithm.pack(
        anchor="w",
        padx=15,
        pady=12
    )

    algorithm.set(ORIGINAL)

    actions = ctk.CTkFrame(
        controls,
        fg_color="transparent"
    )

    actions.pack(
        fill="x",
        padx=15,
        pady=(0, 12)
    )

    # Statistics cards

    stats_frame = ctk.CTkFrame(
        body,
        fg_color="transparent"
    )

    stats_frame.pack(fill="x", pady=8)

    stats = {}

    for title in [
        "Total Subjects",
        "Total Conflicts",
        "Maximum Degree",
        "Colors Used"
    ]:

        card = ctk.CTkFrame(
            stats_frame,
            fg_color="white"
        )

        card.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Segoe UI", 12)
        ).pack(pady=(10, 5))

        value = ctk.CTkLabel(
            card,
            text="0",
            font=("Segoe UI", 28, "bold"),
            text_color="#2563EB"
        )

        value.pack(pady=(0, 10))

        stats[title] = value

    # Visualization controls

    playback = ctk.CTkFrame(
        body,
        fg_color="white"
    )

    playback.pack(fill="x", pady=8)

    counter = ctk.CTkLabel(
        playback,
        text="No visualization started",
        font=("Segoe UI", 15, "bold")
    )

    counter.pack(
        anchor="w",
        padx=15,
        pady=10
    )

    navigation = ctk.CTkFrame(
        playback,
        fg_color="transparent"
    )

    navigation.pack(fill="x", padx=10, pady=5)

    explanation = ctk.CTkLabel(
        playback,
        text="",
        font=("Segoe UI", 13),
        text_color="#14283F",
        wraplength=650,
        justify="left"
    )

    explanation.pack(
        anchor="w",
        padx=15,
        pady=10
    )

    # Graph area

    graph_frame = ctk.CTkFrame(
        body,
        fg_color="white"
    )

    graph_frame.pack(fill="x", pady=8)

    fig = Figure(
        figsize=(7.5, 3.8),
        dpi=100,
        facecolor="white"
    )

    ax = fig.add_subplot(111)

    canvas = FigureCanvasTkAgg(
        fig,
        master=graph_frame
    )

    canvas.get_tk_widget().pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    status = ctk.CTkLabel(
        body,
        text="",
        font=("Segoe UI", 14),
        wraplength=650
    )

    status.pack(anchor="w", padx=10, pady=5)

    # Pseudocode section

    pseudo_frame = ctk.CTkFrame(
        body,
        fg_color="white"
    )

    pseudo_frame.pack(fill="x", pady=8)

    ctk.CTkLabel(
        pseudo_frame,
        text="Algorithm Pseudocode",
        font=("Segoe UI", 20, "bold")
    ).pack(anchor="w", padx=15, pady=10)

    pseudo_lines = ctk.CTkFrame(
        pseudo_frame,
        fg_color="transparent"
    )

    pseudo_lines.pack(
        fill="x",
        padx=15,
        pady=(0, 12)
    )

    # Detected conflicts table

    table_frame = ctk.CTkFrame(
        body,
        fg_color="white"
    )

    table_frame.pack(fill="x", pady=10)

    ctk.CTkLabel(
        table_frame,
        text="Detected Subject Conflicts",
        font=("Segoe UI", 18, "bold")
    ).pack(anchor="w", padx=15, pady=10)

    table = ttk.Treeview(
        table_frame,
        columns=("Subject1", "Subject2", "Students"),
        show="headings",
        height=6
    )

    table.heading("Subject1", text="Subject 1")
    table.heading("Subject2", text="Subject 2")
    table.heading("Students", text="Common Students")

    for column in ("Subject1", "Subject2", "Students"):

        table.column(
            column,
            width=150,
            anchor="center"
        )

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=table.yview
    )

    table.configure(
        yscrollcommand=scrollbar.set
    )

    scrollbar.pack(side="right", fill="y")

    table.pack(
        fill="x",
        padx=15,
        pady=10
    )

    # Visualization variables

    graph = nx.Graph()
    positions = {}
    steps = []
    current_step = 0
    available_slots = 0
    selected_algorithm = ORIGINAL
    playing = False
    timer = None

    class TraceLimit(Exception):
        pass

    # Draw graph

    def draw_graph(coloring=None, active=None):

        ax.clear()

        nodes = list(graph.nodes())

        if not nodes:

            ax.text(
                0.5,
                0.5,
                "Please add subjects first",
                ha="center",
                va="center",
                transform=ax.transAxes
            )

        else:

            def get_color(number):

                if number < len(PALETTE):
                    return PALETTE[number]

                return plt.get_cmap("hsv")(
                    (number * 0.618034) % 1
                )

            node_colors = []

            for node in nodes:

                if coloring is None:

                    node_colors.append("#2563EB")

                elif node in coloring:

                    node_colors.append(
                        get_color(coloring[node])
                    )

                else:

                    node_colors.append("#94A3B8")

            edge_colors = [
                "#F59E0B" if node == active
                else "#14283F"
                for node in nodes
            ]

            nx.draw_networkx_nodes(
                graph,
                positions,
                nodelist=nodes,
                node_color=node_colors,
                node_size=2000,
                edgecolors=edge_colors,
                linewidths=2,
                ax=ax
            )

            nx.draw_networkx_edges(
                graph,
                positions,
                edge_color="#94A3B8",
                width=2,
                ax=ax
            )

            nx.draw_networkx_labels(
                graph,
                positions,
                font_color="white",
                font_size=10,
                font_weight="bold",
                ax=ax
            )

            nx.draw_networkx_edge_labels(
                graph,
                positions,
                edge_labels=nx.get_edge_attributes(
                    graph,
                    "weight"
                ),
                font_color="#DC2626",
                font_size=9,
                ax=ax
            )

            if coloring is not None:

                legend = []

                for color in sorted(
                    set(coloring.values())
                ):

                    legend.append(
                        Line2D(
                            [0],
                            [0],
                            marker="o",
                            linestyle="none",
                            markerfacecolor=get_color(color),
                            markeredgecolor="none",
                            markersize=10,
                            label=f"Slot {color + 1}"
                        )
                    )

                if len(coloring) < len(nodes):

                    legend.append(
                        Line2D(
                            [0],
                            [0],
                            marker="o",
                            linestyle="none",
                            markerfacecolor="#94A3B8",
                            markeredgecolor="none",
                            markersize=10,
                            label="Unassigned"
                        )
                    )

                if legend:

                    ax.legend(
                        handles=legend,
                        loc="upper center",
                        bbox_to_anchor=(0.5, -0.02),
                        ncol=min(5, len(legend)),
                        fontsize=8
                    )

        ax.set_title(
            selected_algorithm,
            fontsize=13,
            fontweight="bold"
        )

        ax.margins(0.2)
        ax.axis("off")

        fig.tight_layout()

        canvas.draw()

        color_count = (
            len(set(coloring.values()))
            if coloring is not None else 0
        )

        stats["Colors Used"].configure(
            text=str(color_count)
        )

    # Highlight pseudocode

    def highlight_pseudocode(active_line=None):

        for widget in pseudo_lines.winfo_children():
            widget.destroy()

        lines = PSEUDOCODE.get(
            selected_algorithm, []
        )

        if not lines:

            ctk.CTkLabel(
                pseudo_lines,
                text="Select Greedy or Backtracking Algorithm."
            ).pack(anchor="w")

        for index, line in enumerate(lines):

            selected = index == active_line

            ctk.CTkLabel(
                pseudo_lines,
                text=f"{index + 1}. {line}",
                anchor="w",
                height=30,
                font=("Segoe UI", 13),
                fg_color="#DBEAFE" if selected
                else "transparent",
                text_color="#2563EB" if selected
                else "#14283F",
                corner_radius=5
            ).pack(fill="x", pady=2)

    # Stop animation

    def stop_animation():

        nonlocal playing, timer

        playing = False

        if timer is not None:

            try:
                body.after_cancel(timer)

            except TclError:
                pass

            timer = None

        try:
            play_button.configure(text="Auto Play")

        except TclError:
            pass

    # Update navigation buttons

    def update_buttons():

        previous_button.configure(
            state="normal"
            if steps and current_step > 0
            else "disabled"
        )

        next_button.configure(
            state="normal"
            if steps and current_step < len(steps) - 1
            else "disabled"
        )

        reset_button.configure(
            state="normal" if steps
            else "disabled"
        )

        play_button.configure(
            state="normal" if len(steps) > 1
            else "disabled"
        )

    # Show current step

    def render_step():

        if not steps:
            return

        coloring, line, description, active = (
            steps[current_step]
        )

        draw_graph(coloring, active)

        highlight_pseudocode(line)

        counter.configure(
            text=f"Step {current_step + 1} of {len(steps)}"
        )

        explanation.configure(
            text=description
        )

        if current_step == len(steps) - 1:

            valid = validate_coloring(
                graph,
                coloring
            )

            fits = (
                valid
                and len(set(coloring.values()))
                <= available_slots
            )

            status.configure(
                text=(
                    "Valid coloring within available slots."
                    if fits else
                    "No complete coloring within available slots."
                ),
                text_color="#16A34A"
                if fits else "#DC2626"
            )

        else:

            status.configure(
                text="Algorithm visualization in progress.",
                text_color="#64748B"
            )

        update_buttons()

    # Next and previous steps

    def move_step(direction):

        nonlocal current_step

        stop_animation()

        if steps:

            current_step = max(
                0,
                min(
                    len(steps) - 1,
                    current_step + direction
                )
            )

            render_step()

    # Reset visualization

    def reset_visualization():

        nonlocal current_step

        stop_animation()

        current_step = 0

        render_step()

    # Automatic playback

    def animation_tick():

        nonlocal timer, current_step

        timer = None

        if not playing:
            return

        if current_step >= len(steps) - 1:

            stop_animation()
            return

        current_step += 1

        render_step()

        if current_step < len(steps) - 1:

            timer = body.after(
                650,
                animation_tick
            )

        else:

            stop_animation()

    def toggle_animation():

        nonlocal playing, timer, current_step

        if playing:

            stop_animation()
            return

        if len(steps) < 2:
            return

        if current_step == len(steps) - 1:

            current_step = 0
            render_step()

        playing = True

        play_button.configure(text="Pause")

        timer = body.after(
            650,
            animation_tick
        )

    # Load graph from database

    def load_graph():

        nonlocal graph
        nonlocal positions
        nonlocal available_slots
        nonlocal selected_algorithm
        nonlocal current_step

        stop_animation()

        steps.clear()

        current_step = 0

        selected_algorithm = algorithm.get()

        graph = build_conflict_graph()

        conn = connect()

        try:

            available_slots = conn.execute(
                "SELECT COUNT(*) FROM exam_slots"
            ).fetchone()[0]

        finally:
            conn.close()

        positions = (
            nx.spring_layout(graph, seed=42)
            if graph.number_of_nodes() > 0
            else {}
        )

        for row in table.get_children():
            table.delete(row)

        for a, b, data in graph.edges(data=True):

            table.insert(
                "",
                "end",
                values=(
                    a,
                    b,
                    data["weight"]
                )
            )

        stats["Total Subjects"].configure(
            text=str(graph.number_of_nodes())
        )

        stats["Total Conflicts"].configure(
            text=str(graph.number_of_edges())
        )

        stats["Maximum Degree"].configure(
            text=str(
                max(
                    dict(graph.degree()).values(),
                    default=0
                )
            )
        )

        counter.configure(
            text="No visualization started"
        )

        explanation.configure(text="")

        status.configure(text="")

        draw_graph()

        highlight_pseudocode()

        update_buttons()

    # Generate graph or record algorithm steps

    def generate_graph(visualize=False):

        load_graph()

        if graph.number_of_nodes() == 0:

            messagebox.showwarning(
                "Warning",
                "Please add subjects first."
            )

            return

        if selected_algorithm == ORIGINAL:

            if visualize:

                messagebox.showwarning(
                    "Select Algorithm",
                    "Select Greedy or Backtracking first."
                )

            return

        deadline = time.perf_counter() + 4

        def record_step(
            coloring,
            line,
            description,
            active
        ):

            if (
                len(steps) >= 5000
                or time.perf_counter() > deadline
            ):

                raise TraceLimit()

            if visualize:

                steps.append(
                    (
                        coloring,
                        line,
                        description,
                        active
                    )
                )

        try:

            if selected_algorithm == GREEDY:

                result = greedy_coloring(
                    graph,
                    on_step=record_step
                )

            else:

                result = backtracking_coloring(
                    graph,
                    available_slots,
                    on_step=record_step
                )

        except (TraceLimit, RecursionError):

            steps.clear()

            status.configure(
                text="Search limit reached. "
                     "Try Greedy or a smaller dataset.",
                text_color="#DC2626"
            )

            update_buttons()
            return

        if visualize and steps:

            render_step()

        else:

            coloring = result["coloring"]

            draw_graph(coloring)

            valid = validate_coloring(
                graph,
                coloring
            )

            fits = (
                valid
                and result["slots_used"]
                <= available_slots
            )

            status.configure(
                text=f'Valid coloring - {result["slots_used"]} slots required.'
                if fits else
                "No complete coloring within available slots.",
                text_color="#16A34A"
                if fits else "#DC2626"
            )

    # Main buttons

    ctk.CTkButton(
        actions,
        text="Generate Graph",
        width=150,
        height=38,
        command=generate_graph
    ).pack(side="left", padx=5)

    ctk.CTkButton(
        actions,
        text="Start Visualization",
        width=170,
        height=38,
        fg_color="#15803D",
        command=lambda: generate_graph(True)
    ).pack(side="left", padx=5)

    previous_button = ctk.CTkButton(
        navigation,
        text="Previous",
        width=100,
        command=lambda: move_step(-1)
    )

    previous_button.pack(side="left", padx=5)

    next_button = ctk.CTkButton(
        navigation,
        text="Next Step",
        width=100,
        command=lambda: move_step(1)
    )

    next_button.pack(side="left", padx=5)

    play_button = ctk.CTkButton(
        navigation,
        text="Auto Play",
        width=100,
        fg_color="#15803D",
        command=toggle_animation
    )

    play_button.pack(side="left", padx=5)

    reset_button = ctk.CTkButton(
        navigation,
        text="Reset",
        width=80,
        fg_color="#64748B",
        command=reset_visualization
    )

    reset_button.pack(side="left", padx=5)

    def on_destroy(event):

        if event.widget == body:
            stop_animation()

    body.bind(
        "<Destroy>",
        on_destroy,
        add="+"
    )

    load_graph()
