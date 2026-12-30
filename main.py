
import customtkinter as ctk

from tkinter import ttk
from pathlib import Path
from PIL import Image, ImageDraw

from database import create_tables, connect
from students import show_students
from subjects import show_subjects
from enrollments import show_enrollments
from rooms import show_rooms
from exam_slots import show_exam_slots
from conflict_graph import show_conflict_graph
from timetable import show_timetable
from performance import show_performance


# Initialize database

create_tables()


# Application settings

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

NAVY = "#14283F"
BLUE = "#2563EB"
BACKGROUND = "#F1F5F9"
WHITE = "#FFFFFF"
GRAY = "#64748B"

app = ctk.CTk()

app.title("ExamEase | Smart Examination Management System")
app.geometry("1250x800")
app.minsize(1050, 700)
app.configure(fg_color=BACKGROUND)


# Professional table styling

style = ttk.Style()

style.theme_use("clam")

style.configure(
    "Treeview",
    background=WHITE,
    foreground=NAVY,
    fieldbackground=WHITE,
    rowheight=32,
    font=("Segoe UI", 11),
    borderwidth=0
)

style.configure(
    "Treeview.Heading",
    background=NAVY,
    foreground=WHITE,
    font=("Segoe UI", 11, "bold"),
    relief="flat"
)

style.map(
    "Treeview",
    background=[("selected", BLUE)],
    foreground=[("selected", WHITE)]
)

style.map(
    "Treeview.Heading",
    background=[("active", "#294866")]
)


# Clear application screen

def clear_screen():

    for widget in app.winfo_children():
        widget.destroy()


# Dashboard

def show_dashboard():

    clear_screen()

    # Sidebar

    sidebar = ctk.CTkFrame(
        app,
        width=235,
        fg_color=NAVY,
        corner_radius=0
    )

    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    ctk.CTkLabel(
        sidebar,
        text="ExamEase",
        font=("Segoe UI", 32, "bold"),
        text_color=WHITE
    ).pack(pady=(30, 3))

    ctk.CTkLabel(
        sidebar,
        text="EXAM MANAGEMENT SYSTEM",
        font=("Segoe UI", 10),
        text_color="#94A3B8"
    ).pack(pady=(0, 25))

    ctk.CTkFrame(
        sidebar,
        height=1,
        fg_color="#334155"
    ).pack(fill="x", padx=20, pady=(0, 15))

    # Main area

    main_area = ctk.CTkFrame(
        app,
        fg_color=BACKGROUND,
        corner_radius=0
    )

    main_area.pack(
        side="right",
        fill="both",
        expand=True
    )

    # Top navigation bar

    topbar = ctk.CTkFrame(
        main_area,
        fg_color=WHITE,
        height=60,
        corner_radius=0
    )

    topbar.pack(fill="x")
    topbar.pack_propagate(False)

    back_button = ctk.CTkButton(
        topbar,
        text="←",
        width=42,
        height=34,
        fg_color="transparent",
        border_width=1,
        border_color=BLUE,
        text_color=BLUE,
        hover_color="#DBEAFE",
        font=("Segoe UI", 22, "bold"),
        command=show_welcome
    )
    back_button.pack(side="left", padx=(20, 0))

    ctk.CTkLabel(
        topbar,
        text="Namal University  |  Examination System",
        font=("Segoe UI", 14, "bold"),
        text_color=NAVY
    ).pack(side="left", padx=25)

    ctk.CTkLabel(
        topbar,
        text="Administrator",
        font=("Segoe UI", 13),
        text_color=GRAY
    ).pack(side="right", padx=25)

    # Main content

    content = ctk.CTkFrame(
        main_area,
        fg_color=BACKGROUND,
        corner_radius=0
    )

    content.pack(fill="both", expand=True)

    buttons = {}

    # Change page

    def show_page(page):

        back_button.configure(
            command=show_welcome if page == "Dashboard"
            else lambda: show_page("Dashboard")
        )

        for widget in content.winfo_children():
            widget.destroy()

        for name, button in buttons.items():

            button.configure(
                fg_color=BLUE if name == page
                else "transparent"
            )

        ctk.CTkLabel(
            content,
            text=page,
            font=("Segoe UI", 30, "bold"),
            text_color=NAVY
        ).pack(
            anchor="w",
            padx=30,
            pady=(20, 8)
        )

        # Dashboard content

        if page == "Dashboard":

            body = ctk.CTkScrollableFrame(
                content,
                fg_color="transparent"
            )

            body.pack(
                fill="both",
                expand=True,
                padx=20,
                pady=5
            )

            # Welcome banner

            banner = ctk.CTkFrame(
                body,
                fg_color="#1E40AF",
                corner_radius=15
            )

            banner.pack(
                fill="x",
                padx=5,
                pady=10
            )

            ctk.CTkLabel(
                banner,
                text="Welcome to ExamEase!",
                font=("Segoe UI", 28, "bold"),
                text_color=WHITE
            ).pack(
                anchor="w",
                padx=25,
                pady=(20, 5)
            )

            ctk.CTkLabel(
                banner,
                text="Generate intelligent and conflict-free examination schedules.",
                font=("Segoe UI", 14),
                text_color="#DBEAFE",
                wraplength=650,
                justify="left"
            ).pack(
                anchor="w",
                padx=25,
                pady=5
            )

            ctk.CTkButton(
                banner,
                text="Generate Timetable",
                fg_color=WHITE,
                text_color="#1E40AF",
                hover_color="#DBEAFE",
                font=("Segoe UI", 14, "bold"),
                width=210,
                height=42,
                command=lambda: show_page("Timetable")
            ).pack(
                anchor="w",
                padx=25,
                pady=(12, 20)
            )

            # Database statistics

            conn = connect()

            try:

                total_students = conn.execute(
                    "SELECT COUNT(*) FROM students"
                ).fetchone()[0]

                total_subjects = conn.execute(
                    "SELECT COUNT(*) FROM subjects"
                ).fetchone()[0]

                total_rooms = conn.execute(
                    "SELECT COUNT(*) FROM rooms"
                ).fetchone()[0]

                total_slots = conn.execute(
                    "SELECT COUNT(*) FROM exam_slots"
                ).fetchone()[0]

            finally:

                conn.close()

            cards = ctk.CTkFrame(
                body,
                fg_color="transparent"
            )

            cards.pack(
                fill="x",
                pady=12
            )

            statistics = [
                (
                    "Total Students",
                    total_students,
                    "#2563EB",
                    "Students"
                ),
                (
                    "Total Subjects",
                    total_subjects,
                    "#9333EA",
                    "Subjects"
                ),
                (
                    "Exam Rooms",
                    total_rooms,
                    "#16A34A",
                    "Rooms"
                ),
                (
                    "Available Slots",
                    total_slots,
                    "#D97706",
                    "Exam Slots"
                )
            ]

            for index, item in enumerate(statistics):

                title, value, color, target = item

                cards.grid_columnconfigure(
                    index,
                    weight=1,
                    uniform="cards"
                )

                card = ctk.CTkFrame(
                    cards,
                    fg_color=WHITE,
                    corner_radius=12
                )

                card.grid(
                    row=0,
                    column=index,
                    sticky="nsew",
                    padx=5,
                    pady=5
                )

                ctk.CTkFrame(
                    card,
                    height=5,
                    fg_color=color,
                    corner_radius=5
                ).pack(
                    fill="x",
                    padx=12,
                    pady=(12, 5)
                )

                ctk.CTkLabel(
                    card,
                    text=title,
                    font=("Segoe UI", 13),
                    text_color=GRAY
                ).pack(pady=(10, 5))

                ctk.CTkLabel(
                    card,
                    text=str(value),
                    font=("Segoe UI", 36, "bold"),
                    text_color=color
                ).pack(pady=5)

                ctk.CTkButton(
                    card,
                    text="View Details",
                    width=110,
                    height=30,
                    fg_color="transparent",
                    text_color=color,
                    hover_color="#F1F5F9",
                    font=("Segoe UI", 12),
                    command=lambda p=target: show_page(p)
                ).pack(pady=(5, 12))

            # Algorithm information

            algorithm_frame = ctk.CTkFrame(
                body,
                fg_color=WHITE,
                corner_radius=12
            )

            algorithm_frame.pack(
                fill="x",
                padx=5,
                pady=10
            )

            ctk.CTkLabel(
                algorithm_frame,
                text="Scheduling Algorithms",
                font=("Segoe UI", 20, "bold"),
                text_color=NAVY
            ).pack(
                anchor="w",
                padx=20,
                pady=(18, 10)
            )

            algorithms = [
                (
                    "Greedy Graph Coloring",
                    "Fast scheduling using degree-based vertex ordering.",
                    "#2563EB"
                ),
                (
                    "Backtracking Algorithm",
                    "Searches for a valid minimum-color assignment.",
                    "#16A34A"
                )
            ]

            for name, description, color in algorithms:

                row = ctk.CTkFrame(
                    algorithm_frame,
                    fg_color="#F8FAFC",
                    corner_radius=8
                )

                row.pack(
                    fill="x",
                    padx=20,
                    pady=5
                )

                ctk.CTkLabel(
                    row,
                    text=name,
                    font=("Segoe UI", 16, "bold"),
                    text_color=color
                ).pack(
                    anchor="w",
                    padx=15,
                    pady=(10, 2)
                )

                ctk.CTkLabel(
                    row,
                    text=description,
                    font=("Segoe UI", 13),
                    text_color=GRAY,
                    wraplength=650,
                    justify="left"
                ).pack(
                    anchor="w",
                    padx=15,
                    pady=(0, 10)
                )

            ctk.CTkButton(
                algorithm_frame,
                text="Compare Algorithms",
                width=200,
                height=38,
                font=("Segoe UI", 13, "bold"),
                command=lambda: show_page(
                    "Performance Analysis"
                )
            ).pack(
                anchor="w",
                padx=20,
                pady=15
            )

        elif page == "Students":
            show_students(content)

        elif page == "Subjects":
            show_subjects(content)

        elif page == "Enrollments":

            scroll_body = ctk.CTkScrollableFrame(
                content,
                fg_color="transparent"
            )

            scroll_body.pack(
                fill="both",
                expand=True,
                padx=10,
                pady=5
            )

            show_enrollments(scroll_body)

        elif page == "Rooms":
            show_rooms(content)

        elif page == "Exam Slots":

            scroll_body = ctk.CTkScrollableFrame(
                content,
                fg_color="transparent"
            )

            scroll_body.pack(
                fill="both",
                expand=True,
                padx=10,
                pady=5
            )

            show_exam_slots(scroll_body)

        elif page == "Conflict Graph":
            show_conflict_graph(content)

        elif page == "Timetable":
            show_timetable(content)

        elif page == "Performance Analysis":
            show_performance(content)

    # Sidebar navigation

    pages = [
        ("Dashboard", "⌂"),
        ("Students", "♙"),
        ("Subjects", "▤"),
        ("Enrollments", "☷"),
        ("Rooms", "▣"),
        ("Exam Slots", "▦"),
        ("Conflict Graph", "◇"),
        ("Timetable", "▥"),
        ("Performance Analysis", "▨")
    ]

    for page, symbol in pages:

        button = ctk.CTkButton(
            sidebar,
            text=f"{symbol}   {page}",
            height=36,
            anchor="w",
            fg_color="transparent",
            hover_color="#294866",
            text_color=WHITE,
            corner_radius=8,
            font=("Segoe UI", 14),
            command=lambda p=page: show_page(p)
        )

        button.pack(
            fill="x",
            padx=15,
            pady=2
        )

        buttons[page] = button

    # Sidebar footer

    ctk.CTkLabel(
        sidebar,
        text="ExamEase v1.0\nAnalysis of Algorithms Project",
        font=("Segoe UI", 11),
        text_color="#94A3B8",
        justify="center"
    ).pack(
        side="bottom",
        pady=15
    )

    show_page("Dashboard")


# Professional welcome screen

def show_welcome():

    clear_screen()

    # Left branding panel

    left = ctk.CTkFrame(
        app,
        width=420,
        fg_color=NAVY,
        corner_radius=0
    )

    left.pack(side="left", fill="y")
    left.pack_propagate(False)

    logo_path = Path(__file__).with_name("namal_logo.png")
    try:
        with Image.open(logo_path) as source:
            image = source.convert("RGBA")
        image.thumbnail((230, 150), Image.Resampling.LANCZOS)
        logo = ctk.CTkImage(light_image=image, dark_image=image,
                            size=image.size)
        logo_label = ctk.CTkLabel(left, text="", image=logo,
                                  fg_color=WHITE, corner_radius=12)
        logo_label.image = logo
        logo_label.pack(pady=(70, 15), ipadx=12, ipady=12)
    except (OSError, ValueError):
        ctk.CTkLabel(left, text="N", font=("Segoe UI", 85, "bold"),
                     text_color=WHITE).pack(pady=(70, 15))

    ctk.CTkLabel(
        left,
        text="NAMAL UNIVERSITY",
        font=("Segoe UI", 25, "bold"),
        text_color=WHITE
    ).pack(pady=10)

    ctk.CTkLabel(
        left,
        text="Department of Computer Science",
        font=("Segoe UI", 14),
        text_color="#CBD5E1"
    ).pack(pady=5)

    ctk.CTkFrame(
        left,
        height=2,
        fg_color="#475569"
    ).pack(
        fill="x",
        padx=50,
        pady=30
    )

    ctk.CTkLabel(
        left,
        text="Analysis of Algorithms",
        font=("Segoe UI", 20, "bold"),
        text_color=WHITE
    ).pack(pady=10)

    ctk.CTkLabel(
        left,
        text="5th Semester | Semester Project",
        font=("Segoe UI", 15),
        text_color="#94A3B8"
    ).pack(pady=5)

    # Right welcome panel

    right = ctk.CTkFrame(
        app,
        fg_color=BACKGROUND,
        corner_radius=0
    )

    right.pack(
        side="right",
        fill="both",
        expand=True
    )

    center = ctk.CTkFrame(
        right,
        fg_color="transparent"
    )

    center.place(
        relx=0.5,
        rely=0.48,
        anchor="center"
    )

    ctk.CTkLabel(
        center,
        text="ExamEase",
        font=("Segoe UI", 65, "bold"),
        text_color=NAVY
    ).pack(pady=(10, 5))

    ctk.CTkLabel(
        center,
        text="Smart Exam Timetable Generator",
        font=("Segoe UI", 23, "bold"),
        text_color=BLUE
    ).pack(pady=10)

    ctk.CTkLabel(
        center,
        text=(
            "Intelligent examination scheduling using\n"
            "Graph Coloring and Backtracking Algorithms"
        ),
        font=("Segoe UI", 16),
        text_color=GRAY,
        justify="center"
    ).pack(pady=15)

    ctk.CTkButton(
        center,
        text="Get Started",
        width=250,
        height=55,
        corner_radius=10,
        fg_color=BLUE,
        hover_color="#1D4ED8",
        font=("Segoe UI", 19, "bold"),
        command=show_dashboard
    ).pack(pady=(25, 10))

    ctk.CTkButton(
        center, text="About Project", width=250, height=45,
        corner_radius=10, fg_color="transparent", border_width=2,
        border_color=BLUE, text_color=BLUE, hover_color="#DBEAFE",
        font=("Segoe UI", 15, "bold"), command=show_about
    ).pack(pady=(0, 15))

    ctk.CTkLabel(
        center,
        text="Smart Scheduling  |  Conflict-Free Exams",
        font=("Segoe UI", 12),
        text_color=GRAY
    ).pack(pady=10)

    ctk.CTkLabel(
        right,
        text="ExamEase v1.0  |  Academic Project",
        font=("Segoe UI", 12),
        text_color=GRAY
    ).pack(
        side="bottom",
        pady=20
    )


# About Project page

def show_about(from_dashboard=False):
    clear_screen()
    header = ctk.CTkFrame(app, fg_color=NAVY, corner_radius=0)
    header.pack(fill="x")
    ctk.CTkButton(header,
                  text="←",
                  font=("Segoe UI", 22, "bold"),
                  command=show_dashboard if from_dashboard else show_welcome,
                  fg_color="#294866", width=42).pack(side="left", padx=25, pady=15)
    ctk.CTkLabel(header, text="About Project", text_color=WHITE,
                 font=("Segoe UI", 24, "bold")).pack(side="left", padx=15)
    body = ctk.CTkScrollableFrame(app, fg_color=BACKGROUND)
    body.pack(fill="both", expand=True, padx=30, pady=15)
    banner = ctk.CTkFrame(body, fg_color=NAVY, corner_radius=15)
    banner.pack(fill="x", pady=(0, 15))
    ctk.CTkLabel(banner, text="ExamEase", text_color=WHITE,
                 font=("Segoe UI", 40, "bold")).pack(pady=(18, 2))
    ctk.CTkLabel(banner, text="Smart Exam Timetable Generator",
                 text_color="#DBEAFE", font=("Segoe UI", 18)).pack(pady=(0, 18))
    ctk.CTkLabel(body, text="Development Team", text_color=NAVY,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", pady=8)
    team = ctk.CTkFrame(body, fg_color="transparent")
    team.pack(fill="x")
    members = [
        ("graph", "Aimen Shafiq", "NUM-BSCS-2024-04", "Greedy Algorithm & GUI Visualization"),
        ("database", "Laiba Taj", "NUM-BSCS-2024-31", "Database & Conflict Graph Generation"),
        ("tree", "Areeba Tahir", "NUM-BSCS-2024-15", "Backtracking Algorithm & Performance Analysis")
    ]
    for i, (symbol, name, reg_id, role) in enumerate(members):
        team.grid_columnconfigure(i, weight=1, uniform="team")
        card = ctk.CTkFrame(team, fg_color=WHITE, corner_radius=12)
        card.grid(row=0, column=i, sticky="nsew", padx=6, pady=5)
        artwork = Image.new("RGBA", (132, 132), (0, 0, 0, 0))
        draw = ImageDraw.Draw(artwork)
        draw.ellipse((1, 1, 131, 131), fill="#DBEAFE")
        if symbol == "graph":
            points = [(66, 32), (35, 88), (97, 88)]
            for a, b in [(0, 1), (0, 2), (1, 2)]:
                draw.line([points[a], points[b]], fill=BLUE, width=5)
            for x, y in points:
                draw.ellipse((x-9, y-9, x+9, y+9), fill=BLUE)
        elif symbol == "database":
            draw.rounded_rectangle((36, 39, 96, 94), radius=10, outline=BLUE, width=5)
            draw.ellipse((36, 29, 96, 52), fill="#DBEAFE", outline=BLUE, width=5)
            for y in (52, 68):
                draw.arc((36, y, 96, y+23), 0, 180, fill=BLUE, width=5)
        else:
            points = [(66, 30), (40, 61), (92, 61), (26, 96), (54, 96), (78, 96), (106, 96)]
            for a, b in [(0,1),(0,2),(1,3),(1,4),(2,5),(2,6)]:
                draw.line([points[a], points[b]], fill=BLUE, width=4)
            for x, y in points:
                draw.ellipse((x-7, y-7, x+7, y+7), fill=BLUE)
        icon_image = ctk.CTkImage(light_image=artwork, dark_image=artwork, size=(66, 66))
        icon_label = ctk.CTkLabel(card, text="", image=icon_image)
        icon_label.image = icon_image
        icon_label.pack(pady=(18, 8))
        ctk.CTkLabel(card, text=name, text_color=NAVY,
                     font=("Segoe UI", 19, "bold")).pack(pady=3)
        ctk.CTkLabel(card, text=reg_id, text_color=GRAY,
                     font=("Segoe UI", 13)).pack(pady=3)
        ctk.CTkLabel(card, text=role, text_color=BLUE, wraplength=220,
                     font=("Segoe UI", 13), justify="center").pack(padx=10, pady=(5, 18))
    info = ctk.CTkFrame(body, fg_color=WHITE, corner_radius=12)
    info.pack(fill="x", pady=15)
    ctk.CTkLabel(info, text="Course Information", text_color=NAVY,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w", padx=20, pady=(15, 8))
    for label, value in [("Instructor", "Sir Sahzad Arif"),
                         ("Course", "Analysis of Algorithms"),
                         ("Semester", "5th Semester"),
                         ("University", "Namal University"),
                         ("Department", "Computer Science")]:
        row = ctk.CTkFrame(info, fg_color="#F8FAFC", corner_radius=6)
        row.pack(fill="x", padx=20, pady=3)
        ctk.CTkLabel(row, text=label, text_color=GRAY,
                     font=("Segoe UI", 14)).pack(side="left", padx=12, pady=6)
        ctk.CTkLabel(row, text=value, text_color=NAVY,
                     font=("Segoe UI", 14, "bold")).pack(side="right", padx=12, pady=6)
    ctk.CTkButton(body, text="Back to Dashboard" if from_dashboard else "Get Started",
                  command=show_dashboard,
                  width=220, height=45, font=("Segoe UI", 16, "bold")).pack(pady=15)


# Start application

show_welcome()

app.mainloop()
