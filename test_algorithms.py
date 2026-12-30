
from conflict_graph import build_conflict_graph

from algorithms import (
    greedy_coloring,
    backtracking_coloring,
    validate_coloring
)

from database import connect


graph = build_conflict_graph()

conn = connect()

available_slots = conn.execute(
    "SELECT COUNT(*) FROM exam_slots"
).fetchone()[0]

conn.close()


print("=" * 45)
print("EXAMEASE - ALGORITHM TESTING")
print("=" * 45)

print("Total Subjects:", graph.number_of_nodes())
print("Total Conflicts:", graph.number_of_edges())
print("Available Slots:", available_slots)


# Greedy Algorithm

greedy = greedy_coloring(graph)

print("\nGREEDY GRAPH COLORING")
print("-" * 45)

for subject, color in greedy["coloring"].items():

    print(subject, "-> Slot", color + 1)

print("Slots Used:", greedy["slots_used"])

print(
    "Execution Time:",
    round(greedy["execution_time"], 6),
    "ms"
)

print("Operations:", greedy["operations"])

print(
    "Conflict Free:",
    validate_coloring(graph, greedy["coloring"])
)

print(
    "Fits Available Slots:",
    greedy["slots_used"] <= available_slots
)


# Backtracking Algorithm

backtracking = backtracking_coloring(
    graph,
    available_slots
)

print("\nBACKTRACKING GRAPH COLORING")
print("-" * 45)

if backtracking["success"]:

    for subject, color in backtracking["coloring"].items():

        print(subject, "-> Slot", color + 1)

    print(
        "Slots Used:",
        backtracking["slots_used"]
    )

    print(
        "Execution Time:",
        round(backtracking["execution_time"], 6),
        "ms"
    )

    print(
        "Operations:",
        backtracking["operations"]
    )

    print(
        "Conflict Free:",
        validate_coloring(
            graph,
            backtracking["coloring"]
        )
    )

else:

    print("No valid schedule found.")

print("=" * 45)
