
from database import connect


def allocate_rooms(coloring):

    conn = connect()

    try:

        rooms = conn.execute("""
            SELECT room_id, room_name, capacity
            FROM rooms
            ORDER BY capacity, room_id
        """).fetchall()

        students = conn.execute("""
            SELECT subjects.subject_code,
                   COUNT(enrollments.student_id)
            FROM subjects
            LEFT JOIN enrollments
            ON subjects.subject_code =
               enrollments.subject_code
            GROUP BY subjects.subject_code
        """).fetchall()

    finally:

        conn.close()

    student_counts = dict(students)

    allocation = {}
    used_rooms = {}

    room_usage = {
        room[0]: 0 for room in rooms
    }

    subjects = sorted(
        coloring,
        key=lambda subject: (
            coloring[subject],
            -student_counts.get(subject, 0),
            subject
        )
    )

    for subject in subjects:

        slot = coloring[subject]
        required = student_counts.get(subject, 0)

        if slot not in used_rooms:
            used_rooms[slot] = set()

        available_rooms = []

        for room_id, room_name, capacity in rooms:

            if (
                capacity >= required
                and room_id not in used_rooms[slot]
            ):

                available_rooms.append(
                    (room_id, room_name, capacity)
                )

        available_rooms.sort(
            key=lambda room: (
                room_usage[room[0]],
                room[2],
                room[0]
            )
        )

        allocation[subject] = None

        if available_rooms:

            room_id, room_name, capacity = (
                available_rooms[0]
            )

            allocation[subject] = {
                "room_id": room_id,
                "room_name": room_name,
                "capacity": capacity,
                "students": required
            }

            used_rooms[slot].add(room_id)

            room_usage[room_id] += 1

    return allocation
