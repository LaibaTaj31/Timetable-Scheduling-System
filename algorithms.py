
import time


# Greedy Graph Coloring Algorithm

def greedy_coloring(graph, on_step=None):

    start_time = time.perf_counter()

    nodes = sorted(
        graph.nodes(),
        key=lambda node: (-graph.degree(node), node)
    )

    coloring = {}
    operations = 0

    def emit(line, explanation, node=None):
        if on_step is not None:
            on_step(
                dict(coloring),
                line,
                explanation,
                node
            )

    if on_step is not None:
        emit(
            0,
            "Vertices sorted by descending degree: "
            + ", ".join(str(n) for n in nodes)
        )

    for node in nodes:

        used_colors = set()

        for neighbor in graph.neighbors(node):

            operations += 1

            if neighbor in coloring:
                used_colors.add(coloring[neighbor])

        if on_step is not None:

            blocked = ", ".join(
                str(c + 1)
                for c in sorted(used_colors)
            ) or "none"

            emit(
                1,
                f"{node}: Neighbors use slots {blocked}.",
                node
            )

        color = 0

        while color in used_colors:

            if on_step is not None:
                emit(
                    2,
                    f"{node}: Reject Slot {color + 1}.",
                    node
                )

            color += 1

        coloring[node] = color

        if on_step is not None:
            emit(
                3,
                f"{node}: Assigned Slot {color + 1}.",
                node
            )

    if on_step is not None:
        emit(4, "Greedy coloring completed.")

    execution_time = (
        time.perf_counter() - start_time
    ) * 1000

    return {
        "coloring": coloring,
        "slots_used": len(set(coloring.values())),
        "execution_time": execution_time,
        "operations": operations
    }


# Backtracking Graph Coloring Algorithm

def backtracking_coloring(
    graph,
    max_slots,
    on_step=None
):

    start_time = time.perf_counter()

    nodes = sorted(
        graph.nodes(),
        key=lambda node: (-graph.degree(node), node)
    )

    coloring = {}
    operations = 0

    def emit(line, explanation, node=None):

        if on_step is not None:

            on_step(
                dict(coloring),
                line,
                explanation,
                node
            )

    def is_safe(node, color):

        nonlocal operations

        for neighbor in graph.neighbors(node):

            operations += 1

            if coloring.get(neighbor) == color:

                if on_step is not None:

                    emit(
                        2,
                        f"{node}: Reject Slot {color + 1}. "
                        f"It is used by {neighbor}.",
                        node
                    )

                return False

        return True

    def solve(index, total_colors):

        if index == len(nodes):
            return True

        node = nodes[index]

        for color in range(total_colors):

            if on_step is not None:

                emit(
                    1,
                    f"{node}: Trying Slot {color + 1}.",
                    node
                )

            if is_safe(node, color):

                coloring[node] = color

                if on_step is not None:

                    emit(
                        3,
                        f"{node}: Assigned Slot {color + 1}.",
                        node
                    )

                if solve(index + 1, total_colors):
                    return True

                del coloring[node]

                if on_step is not None:

                    emit(
                        4,
                        f"Backtracking: Removed {node} "
                        f"from Slot {color + 1}.",
                        node
                    )

        return False

    success = False

    if not nodes:

        success = True

    else:

        for total_colors in range(
            1,
            min(max_slots, len(nodes)) + 1
        ):

            coloring.clear()

            if on_step is not None:

                emit(
                    0,
                    f"Trying {total_colors} exam slots."
                )

            if solve(0, total_colors):

                success = True
                break

            if on_step is not None:

                emit(
                    5,
                    f"No solution with {total_colors} slots. "
                    "Trying more slots."
                )

    if on_step is not None:

        if success:
            emit(6, "Minimum-color solution found.")

        else:
            emit(
                6,
                "No valid coloring within available slots."
            )

    execution_time = (
        time.perf_counter() - start_time
    ) * 1000

    return {
        "success": success,
        "coloring": coloring.copy() if success else {},
        "slots_used": len(set(coloring.values()))
        if success else 0,
        "execution_time": execution_time,
        "operations": operations
    }


# Validate Graph Coloring

def validate_coloring(graph, coloring):

    if set(graph.nodes()) != set(coloring):
        return False

    for subject1, subject2 in graph.edges():

        if coloring[subject1] == coloring[subject2]:
            return False

    return True
