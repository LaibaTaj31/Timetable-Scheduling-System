# ExamEase — Smart Examination Timetable Generator

An intelligent desktop-based examination scheduling system developed using Python, Graph Theory, and Algorithm Design techniques to automatically generate conflict-free examination timetables.

## Project Overview

ExamEase simplifies examination scheduling by transforming the scheduling problem into a graph coloring problem.

The application identifies conflicts between subjects based on student enrollments, assigns suitable examination slots, allocates rooms according to their capacity, and generates organized examination timetables.

The system also provides interactive algorithm visualization and performance comparison between Greedy and Backtracking graph coloring algorithms.

## Key Features

- Interactive desktop application and dashboard
- Student management
- Subject management
- Student enrollment management
- Examination room management
- Examination slot management
- Automatic conflict graph generation
- Greedy Graph Coloring Algorithm
- Backtracking Graph Coloring Algorithm
- Step-by-step algorithm visualization
- Automated examination timetable generation
- Room allocation based on capacity
- Scheduling conflict detection
- Algorithm performance benchmarking
- Execution time and operation count comparison
- Excel and PDF timetable export
- SQLite database integration

## Algorithms Implemented

### 1. Greedy Graph Coloring

The Greedy algorithm assigns the smallest available color to each vertex after considering the colors assigned to its neighboring vertices.

Subjects are processed in descending order of vertex degree.

Each color represents an examination time slot.

**Advantages:**

- Fast execution
- Simple implementation
- Suitable for larger scheduling problems
- Efficient initial scheduling

**Limitation:** It does not always guarantee the minimum possible number of examination slots.

### 2. Backtracking Graph Coloring

The Backtracking algorithm recursively explores possible color assignments.

If an assignment creates a conflict, the algorithm removes that assignment and explores an alternative.

It searches for the minimum number of colors within the available examination slots.

**Advantages:**

- Systematic exploration of possible schedules
- Minimum-color solution when a valid solution exists
- Effective conflict avoidance

**Limitation:** Execution time can increase significantly for larger datasets.

## System Workflow

1. Add students and subjects.
2. Register student enrollments.
3. Add examination rooms and their capacities.
4. Define available examination dates and time slots.
5. Generate the subject conflict graph.
6. Select a scheduling algorithm.
7. Assign conflict-free examination slots.
8. Validate the generated schedule.
9. Allocate suitable examination rooms.
10. Generate and export the final timetable.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| CustomTkinter | Graphical user interface |
| Tkinter | GUI components |
| SQLite | Database management |
| NetworkX | Conflict graph generation |
| Matplotlib | Graph visualization and performance charts |
| Pillow | Image processing and interface assets |
| OpenPyXL | Excel timetable export |
| ReportLab | PDF timetable export |
| PyInstaller | Desktop application packaging |

## Database Structure

The application uses a local SQLite database named `examease.db`.

The database contains the following tables:

- Students
- Subjects
- Enrollments
- Rooms
- Exam Slots

Database tables are automatically initialized when the application starts.

No separate database server is required.

## Project Structure

```text
Timetable-Scheduling-System/
│
├── main.py
├── algorithms.py
├── conflict_graph.py
├── database.py
├── students.py
├── subjects.py
├── enrollments.py
├── rooms.py
├── exam_slots.py
├── room_allocation.py
├── timetable.py
├── performance.py
├── export_timetable.py
├── test_algorithms.py
├── examease.db
├── namal_logo.png
├── ExamEase.spec
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.12 or a compatible Python 3 version
- Python pip package manager
- Tkinter support
- Git (optional)
- Visual Studio Code (recommended)

### Step 1 — Download the Project

Clone the repository:

```bash
git clone https://github.com/LaibaTaj31/Timetable-Scheduling-System.git
```

Alternatively, click **Code > Download ZIP** on GitHub and extract the downloaded folder.

### Step 2 — Open the Project

Open the extracted project folder in Visual Studio Code.

Open a new terminal in the project directory.

If you cloned the repository, navigate to it using:

```bash
cd Timetable-Scheduling-System
```

### Step 3 — Create a Virtual Environment (Windows)

```powershell
py -m venv .venv
```

### Step 4 — Install Required Libraries

```powershell
.\.venv\Scripts\python.exe -m pip install customtkinter networkx matplotlib pillow openpyxl reportlab
```

### Step 5 — Run the Application

```powershell
.\.venv\Scripts\python.exe main.py
```

The ExamEase desktop application will open automatically.

## How to Use ExamEase

1. Launch the application.
2. Click **Get Started** to open the dashboard.
3. Add or manage students and subjects.
4. Configure student enrollments.
5. Add examination rooms.
6. Define examination dates and time slots.
7. Open the Conflict Graph section.
8. Select Greedy or Backtracking.
9. Generate the timetable.
10. Export the timetable as an Excel or PDF document.

## Algorithm Testing

Run the algorithm testing script using:

```powershell
.\.venv\Scripts\python.exe test_algorithms.py
```

The script evaluates:

- Total subjects
- Total subject conflicts
- Available examination slots
- Slots used
- Execution time
- Number of operations
- Conflict-free schedule validation

## Sample Testing Results

Using the included database:

| Metric | Greedy | Backtracking |
|---|---|---|
| Total subjects | 5 | 5 |
| Available slots | 6 | 6 |
| Slots used | 5 | 5 |
| Conflict-free | Yes | Yes |
| Algorithm operations | 20 | 866 |

Execution time may vary depending on the computer and dataset.

## Performance Analysis

ExamEase provides a dedicated performance analysis section to compare Greedy and Backtracking algorithms using:

- Execution time
- Operation count
- Examination slots used
- Multiple execution benchmarks
- Time and space complexity analysis
- Graphical performance visualization

## Build as a Desktop Application (Optional)

Install PyInstaller:

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
```

Build using the included specification file:

```powershell
.\.venv\Scripts\python.exe -m PyInstaller ExamEase.spec
```

The generated desktop application will be available in the `dist` directory after a successful build.

## Development Team

| Team Member | Contribution |
|---|---|
| Aimen Shafiq | Greedy Algorithm and GUI Visualization |
| Laiba Taj | Database and Conflict Graph Generation |
| Areeba Tahir | Backtracking Algorithm and Performance Analysis |

## Academic Information

- **University:** Namal University, Mianwali
- **Department:** Computer Science
- **Course:** Analysis of Algorithms
- **Semester:** 5th Semester
- **Course Instructor:** Sir Shahzad Arif

## Limitations and Future Improvements

- Backtracking may require more execution time for larger datasets.
- Room allocation requires sufficient available rooms and capacity.
- Future improvements may include additional optimization algorithms, multi-user access, web integration, and advanced scheduling constraints.

## Acknowledgements

We sincerely thank our course instructor, Sir Shahzad Arif, for his valuable guidance and support throughout this project.

This project demonstrates the practical implementation of graph theory, algorithm design, database management, and software development in solving real-world examination scheduling problems.

---

**ExamEase — Smarter Scheduling, Fewer Conflicts.**
