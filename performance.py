
import customtkinter as ctk
import matplotlib.pyplot as plt
import statistics

from tkinter import ttk, messagebox
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from database import connect
from conflict_graph import build_conflict_graph

from algorithms import (
    greedy_coloring,
    backtracking_coloring,
    validate_coloring
)


def show_performance(parent):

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
        text="Compare Greedy and Backtracking Algorithms",
        font=("Segoe UI", 15),
        text_color="#64748B"
    ).pack(anchor="w", pady=5)

    # Control section

    controls = ctk.CTkFrame(
        body,
        fg_color="white",
        corner_radius=12
    )

    controls.pack(fill="x", pady=10)

    ctk.CTkLabel(
        controls,
        text="Algorithm Performance Benchmark",
        font=("Segoe UI", 20, "bold"),
        text_color="#14283F"
    ).pack(anchor="w", padx=20, pady=(15, 5))

    ctk.CTkLabel(
        controls,
        text="Select the number of executions for comparison.",
        font=("Segoe UI", 13),
        text_color="#64748B"
    ).pack(anchor="w", padx=20, pady=5)

    run_frame = ctk.CTkFrame(
        controls,
        fg_color="transparent"
    )

    run_frame.pack(
        anchor="w",
        padx=20,
        pady=(5, 15)
    )

    run_count = ctk.CTkComboBox(
        run_frame,
        values=["1", "10", "50", "100"],
        state="readonly",
        width=130,
        height=40
    )

    run_count.set("100")

    run_count.pack(
        side="left",
        padx=(0, 15)
    )

    status = ctk.CTkLabel(
        body,
        text="Click Compare Algorithms to start benchmarking.",
        font=("Segoe UI", 13),
        text_color="#64748B"
    )

    status.pack(anchor="w", padx=5, pady=5)

    # Results section

    result_frame = ctk.CTkFrame(
        body,
        fg_color="white",
        corner_radius=12
    )

    result_frame.pack(fill="x", pady=10)

    # Graph section

    chart_frame = ctk.CTkFrame(
        body,
        fg_color="white",
        corner_radius=12
    )

    chart_frame.pack(fill="x", pady=10)

    # Complexity section

    complexity_frame = ctk.CTkFrame(
        body,
        fg_color="white",
        corner_radius=12
    )

    complexity_frame.pack(fill="x", pady=10)

    # Summary section

    summary_frame = ctk.CTkFrame(
        body,
        fg_color="white",
        corner_radius=12
    )

    summary_frame.pack(fill="x", pady=10)

    # Benchmark function

    def compare_algorithms():

        graph = build_conflict_graph()

        conn = connect()

        try:

            available_slots = conn.execute(
                "SELECT COUNT(*) FROM exam_slots"
            ).fetchone()[0]

        finally:

            conn.close()

        if graph.number_of_nodes() == 0 or available_slots == 0:

            messagebox.showwarning(
                "Warning",
                "Please add subjects and exam slots."
            )

            return

        runs = int(run_count.get())

        if graph.number_of_nodes() > 10 and runs > 1:

            proceed = messagebox.askyesno(
                "Performance Warning",
                "Backtracking may take a long time "
                "for larger graphs.\n\nContinue?"
            )

            if not proceed:
                return

        compare_button.configure(state="disabled")

        status.configure(
            text=f"Running both algorithms {runs} times...",
            text_color="#2563EB"
        )

        body.update_idletasks()

        for frame in (
            result_frame,
            chart_frame,
            complexity_frame,
            summary_frame
        ):

            for widget in frame.winfo_children():
                widget.destroy()

        greedy_times = []
        backtracking_times = []

        greedy_operations = []
        backtracking_operations = []

        try:

            # Warm-up executions

            greedy_coloring(graph)

            backtracking_coloring(
                graph,
                available_slots
            )

            # Repeated benchmark

            for index in range(runs):

                if index % 2 == 0:

                    greedy = greedy_coloring(graph)

                    backtracking = backtracking_coloring(
                        graph,
                        available_slots
                    )

                else:

                    backtracking = backtracking_coloring(
                        graph,
                        available_slots
                    )

                    greedy = greedy_coloring(graph)

                greedy_times.append(
                    greedy["execution_time"]
                )

                backtracking_times.append(
                    backtracking["execution_time"]
                )

                greedy_operations.append(
                    greedy["operations"]
                )

                backtracking_operations.append(
                    backtracking["operations"]
                )

        except Exception as error:

            status.configure(
                text="Benchmark failed.",
                text_color="#DC2626"
            )

            messagebox.showerror(
                "Benchmark Error",
                str(error)
            )

            return

        finally:

            compare_button.configure(state="normal")

        # Calculate average execution times

        greedy_average = statistics.mean(
            greedy_times
        )

        backtracking_average = statistics.mean(
            backtracking_times
        )

        greedy_avg_operations = statistics.mean(
            greedy_operations
        )

        backtracking_avg_operations = statistics.mean(
            backtracking_operations
        )

        # Validate coloring

        greedy_valid = validate_coloring(
            graph,
            greedy["coloring"]
        )

        backtracking_valid = (
            backtracking["success"]
            and validate_coloring(
                graph,
                backtracking["coloring"]
            )
        )

        greedy_fits = (
            greedy_valid
            and greedy["slots_used"] <= available_slots
        )

        backtracking_fits = (
            backtracking_valid
            and backtracking["slots_used"] <= available_slots
        )

        greedy_utilization = (
            greedy["slots_used"]
            / available_slots * 100
        )

        backtracking_utilization = (
            backtracking["slots_used"]
            / available_slots * 100
        )

        # Results heading

        ctk.CTkLabel(
            result_frame,
            text="Benchmark Results",
            font=("Segoe UI", 20, "bold"),
            text_color="#14283F"
        ).pack(anchor="w", padx=15, pady=(15, 5))

        # Performance table

        table = ttk.Treeview(
            result_frame,
            columns=(
                "Metric",
                "Greedy",
                "Backtracking"
            ),
            show="headings",
            height=14
        )

        table.heading(
            "Metric",
            text="Performance Metric"
        )

        table.heading(
            "Greedy",
            text="Greedy"
        )

        table.heading(
            "Backtracking",
            text="Backtracking"
        )

        table.column(
            "Metric",
            width=270
        )

        table.column(
            "Greedy",
            width=180,
            anchor="center"
        )

        table.column(
            "Backtracking",
            width=180,
            anchor="center"
        )

        rows = [
            (
                "Total Subjects",
                graph.number_of_nodes(),
                graph.number_of_nodes()
            ),
            (
                "Conflict Edges",
                graph.number_of_edges(),
                graph.number_of_edges()
            ),
            (
                "Benchmark Executions",
                runs,
                runs
            ),
            (
                "Available Slots",
                available_slots,
                available_slots
            ),
            (
                "Slots Used",
                greedy["slots_used"],
                backtracking["slots_used"]
                if backtracking_valid else "N/A"
            ),
            (
                "Average Execution Time (ms)",
                f"{greedy_average:.6f}",
                f"{backtracking_average:.6f}"
            ),
            (
                "Minimum Execution Time (ms)",
                f"{min(greedy_times):.6f}",
                f"{min(backtracking_times):.6f}"
            ),
            (
                "Maximum Execution Time (ms)",
                f"{max(greedy_times):.6f}",
                f"{max(backtracking_times):.6f}"
            ),
            (
                "Average Neighbor Checks",
                f"{greedy_avg_operations:.0f}",
                f"{backtracking_avg_operations:.0f}"
            ),
            (
                "Slot Utilization",
                f"{greedy_utilization:.2f}%"
                if greedy_fits else "N/A",
                f"{backtracking_utilization:.2f}%"
                if backtracking_fits else "N/A"
            ),
            (
                "Conflict Free",
                "Yes" if greedy_valid else "No",
                "Yes" if backtracking_valid else "No"
            ),
            (
                "Fits Available Slots",
                "Yes" if greedy_fits else "No",
                "Yes" if backtracking_fits else "No"
            ),
            (
                "Minimum Colors Guaranteed",
                "No",
                "Yes" if backtracking_valid else "N/A"
            ),
            (
                "Search Strategy",
                "Greedy",
                "Recursive Search"
            )
        ]

        table.tag_configure(
            "even",
            background="#F1F5F9"
        )

        table.tag_configure(
            "odd",
            background="#FFFFFF"
        )

        for index, row in enumerate(rows):

            table.insert(
                "",
                "end",
                values=row,
                tags=(
                    "even" if index % 2 == 0 else "odd",
                )
            )

        table.pack(
            fill="x",
            padx=15,
            pady=15
        )

        # Performance graphs

        ctk.CTkLabel(
            chart_frame,
            text="Performance Visualization",
            font=("Segoe UI", 20, "bold"),
            text_color="#14283F"
        ).pack(anchor="w", padx=15, pady=(15, 5))

        fig, axes = plt.subplots(
            1,
            3,
            figsize=(10, 3.8)
        )

        names = [
            "Greedy",
            "Backtracking"
        ]

        colors = [
            "#2563EB",
            "#16A34A"
        ]

        metrics = [
            (
                "Average Execution Time",
                [
                    greedy_average,
                    backtracking_average
                ],
                "Milliseconds"
            ),
            (
                "Average Operations",
                [
                    greedy_avg_operations,
                    backtracking_avg_operations
                ],
                "Neighbor Checks"
            ),
            (
                "Slots Used",
                [
                    greedy["slots_used"],
                    backtracking["slots_used"]
                    if backtracking_valid
                    else float("nan")
                ],
                "Exam Slots"
            )
        ]

        for ax, metric in zip(axes, metrics):

            title, values, ylabel = metric

            bars = ax.bar(
                names,
                values,
                color=colors,
                width=0.5
            )

            ax.set_title(
                title,
                fontsize=11,
                fontweight="bold"
            )

            ax.set_ylabel(ylabel)

            ax.set_ylim(bottom=0)

            ax.tick_params(
                axis="x",
                labelsize=9
            )

            ax.spines["top"].set_visible(False)

            ax.spines["right"].set_visible(False)

            ax.margins(y=0.25)

            ax.grid(
                axis="y",
                alpha=0.2
            )

            ax.set_axisbelow(True)

            for bar, value in zip(bars, values):

                if value != value:
                    continue

                label = (
                    f"{value:.4f}"
                    if title == "Average Execution Time"
                    else f"{value:.0f}"
                )

                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    value,
                    label,
                    ha="center",
                    va="bottom",
                    fontsize=9
                )

            if title == "Slots Used" and not backtracking_valid:

                ax.text(
                    1,
                    0.1,
                    "N/A",
                    ha="center"
                )

        fig.tight_layout(pad=2)

        canvas = FigureCanvasTkAgg(
            fig,
            master=chart_frame
        )

        canvas.draw()

        canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        plt.close(fig)

        # Theoretical complexity

        ctk.CTkLabel(
            complexity_frame,
            text="Time and Space Complexity Analysis",
            font=("Segoe UI", 20, "bold"),
            text_color="#14283F"
        ).pack(anchor="w", padx=20, pady=(15, 10))

        complexity_table = ttk.Treeview(
            complexity_frame,
            columns=(
                "Property",
                "Greedy",
                "Backtracking"
            ),
            show="headings",
            height=6
        )

        complexity_table.heading(
            "Property",
            text="Property"
        )

        complexity_table.heading(
            "Greedy",
            text="Greedy"
        )

        complexity_table.heading(
            "Backtracking",
            text="Backtracking"
        )

        complexity_table.column(
            "Property",
            width=200
        )

        complexity_table.column(
            "Greedy",
            width=220,
            anchor="center"
        )

        complexity_table.column(
            "Backtracking",
            width=220,
            anchor="center"
        )

        complexity_rows = [
            (
                "Time Complexity",
                "O(V log V + E)",
                "O(V log V + V x K^V)"
            ),
            (
                "Auxiliary Space",
                "O(V)",
                "O(V)"
            ),
            (
                "Graph Storage",
                "O(V + E)",
                "O(V + E)"
            ),
            (
                "Approach",
                "Degree-based Greedy",
                "Recursive Backtracking"
            ),
            (
                "Optimal Coloring",
                "Not Guaranteed",
                "Guaranteed if Found"
            ),
            (
                "Scalability",
                "Generally Better",
                "Exponential Worst Case"
            )
        ]

        for row in complexity_rows:

            complexity_table.insert(
                "",
                "end",
                values=row
            )

        complexity_table.pack(
            fill="x",
            padx=15,
            pady=10
        )

        ctk.CTkLabel(
            complexity_frame,
            text=(
                "V = Number of subjects (vertices)\n"
                "E = Number of subject conflicts (edges)\n"
                "K = Maximum number of colors considered\n\n"
                "Complexities exclude database operations, "
                "graph construction and room allocation."
            ),
            font=("Segoe UI", 13),
            text_color="#64748B",
            justify="left",
            wraplength=750
        ).pack(anchor="w", padx=20, pady=(5, 15))

        # Automatic performance summary

        ctk.CTkLabel(
            summary_frame,
            text="Performance Summary",
            font=("Segoe UI", 20, "bold"),
            text_color="#14283F"
        ).pack(anchor="w", padx=20, pady=(15, 10))

        if greedy_average < backtracking_average:

            faster = "Greedy Graph Coloring"

        elif backtracking_average < greedy_average:

            faster = "Backtracking Algorithm"

        else:

            faster = "Both algorithms are equal"

        if greedy_avg_operations > 0:

            operation_ratio = (
                backtracking_avg_operations
                / greedy_avg_operations
            )

            operation_text = (
                f"Backtracking-to-Greedy neighbor-check "
                f"ratio: {operation_ratio:.2f}x"
            )

        else:

            operation_text = (
                "Greedy performed zero neighbor checks."
            )

        summary_text = (
            f"Benchmark executions: {runs}\n\n"
            f"Faster on average: {faster}\n\n"
            f"Greedy average time: "
            f"{greedy_average:.6f} ms\n"
            f"Backtracking average time: "
            f"{backtracking_average:.6f} ms\n\n"
            f"{operation_text}\n\n"
            f"Greedy fits available slots: "
            f"{'Yes' if greedy_fits else 'No'}\n"
            f"Backtracking fits available slots: "
            f"{'Yes' if backtracking_fits else 'No'}\n\n"
            "Greedy is generally suitable for larger "
            "scheduling problems because of its lower "
            "computational complexity.\n\n"
            "Backtracking searches for the minimum number "
            "of colors but may require exponential time.\n\n"
            "Measured execution times depend on the "
            "dataset and computer performance. Room "
            "allocation is not included in this benchmark."
        )

        ctk.CTkLabel(
            summary_frame,
            text=summary_text,
            font=("Segoe UI", 14),
            text_color="#14283F",
            wraplength=800,
            justify="left"
        ).pack(anchor="w", padx=20, pady=(5, 20))

        status.configure(
            text=f"Benchmark completed successfully ({runs} runs per algorithm).",
            text_color="#16A34A"
        )

    # Compare button

    compare_button = ctk.CTkButton(
        run_frame,
        text="Compare Algorithms",
        font=("Segoe UI", 15, "bold"),
        fg_color="#2563EB",
        hover_color="#1D4ED8",
        height=40,
        width=230,
        command=compare_algorithms
    )

    compare_button.pack(side="left")
