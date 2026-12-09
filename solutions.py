"""Python Capstone Project - Student Solutions

Student: Manas Prajapati
Saras Enrollment ID: 26080303
Email: harikrishnmanas@gmail.com
"""

Full_Name = "Manas Prajapati"
Enrolment_no = "26080303"
Email = "harikrishnmanas@gmail.com"


def _shortest_path(start, end, blocked, bounds):
    """Return a shortest path as move labels, or None if no path exists."""
    from collections import deque

    start = tuple(start)
    end = tuple(end)
    blocked = set(map(tuple, blocked))
    xmin, ymin, xmax, ymax = bounds

    if start == end:
        return []

    moves = (
        ("R", (1, 0)),
        ("L", (-1, 0)),
        ("U", (0, 1)),
        ("D", (0, -1)),
    )

    queue = deque([start])
    previous = {start: (None, None)}

    while queue:
        current = queue.popleft()
        for label, (dx, dy) in moves:
            nxt = (current[0] + dx, current[1] + dy)
            if not (xmin <= nxt[0] <= xmax and ymin <= nxt[1] <= ymax):
                continue
            if nxt in blocked or nxt in previous:
                continue

            previous[nxt] = (current, label)
            if nxt == end:
                path = []
                node = end
                while node != start:
                    parent, step = previous[node]
                    path.append(step)
                    node = parent
                path.reverse()
                return path
            queue.append(nxt)

    return None


def _bounds(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs), max(ys)


def _manhattan_path(start, end):
    """Build a shortest unobstructed path from start to end."""
    x, y = start
    tx, ty = end
    path = []
    while x < tx:
        path.append("R")
        x += 1
    while x > tx:
        path.append("L")
        x -= 1
    while y < ty:
        path.append("U")
        y += 1
    while y > ty:
        path.append("D")
        y -= 1
    return path


def level_1(start, end):
    """Move from start to end in the fewest moves."""
    return _manhattan_path(start, end)


def level_2(start, passenger, end):
    """Pick up the passenger, then reach the end."""
    return _manhattan_path(start, passenger) + _manhattan_path(passenger, end)


def level_3(start, end, rock):
    """Reach the end while avoiding the rock."""
    bounds = _bounds([start, end, rock])
    path = _shortest_path(start, end, [rock], bounds)
    return path if path is not None else []


def level_4(start, end, wall, gap):
    """Cross the wall through its only gap and reach the end."""
    xmin, ymin, xmax, ymax = _bounds([start, end])
    gx, gy = gap

    if wall == "row":
        blocked = {(x, gy) for x in range(xmin, xmax + 1) if (x, gy) != gap}
    else:
        blocked = {(gx, y) for y in range(ymin, ymax + 1) if (gx, y) != gap}

    path = _shortest_path(start, end, blocked, (xmin, ymin, xmax, ymax))
    return path if path is not None else []


def level_5(start, stops, end):
    """Visit every delivery stop, then reach the end."""
    from collections import deque

    stops = [tuple(p) for p in stops]
    points = [tuple(start), tuple(end)] + stops
    bounds = _bounds(points)
    xmin, ymin, xmax, ymax = bounds
    start = tuple(start)
    end = tuple(end)

    stop_index = {point: i for i, point in enumerate(stops)}
    full_mask = (1 << len(stops)) - 1
    initial_mask = 0
    if start in stop_index:
        initial_mask |= 1 << stop_index[start]

    queue = deque([(start, initial_mask)])
    previous = {(start, initial_mask): None}
    moves = (
        ("R", (1, 0)),
        ("L", (-1, 0)),
        ("U", (0, 1)),
        ("D", (0, -1)),
    )
    final_state = None

    while queue:
        position, mask = queue.popleft()
        if position == end and mask == full_mask:
            final_state = (position, mask)
            break

        for label, (dx, dy) in moves:
            nxt = (position[0] + dx, position[1] + dy)
            if not (xmin <= nxt[0] <= xmax and ymin <= nxt[1] <= ymax):
                continue
            new_mask = mask
            if nxt in stop_index:
                new_mask |= 1 << stop_index[nxt]
            state = (nxt, new_mask)
            if state in previous:
                continue
            previous[state] = ((position, mask), label)
            queue.append(state)

    if final_state is None:
        return []

    path = []
    state = final_state
    while previous[state] is not None:
        parent, label = previous[state]
        path.append(label)
        state = parent
    path.reverse()
    return path


def level_6(start, passengers, end):
    """Choose the passenger that minimises the complete trip."""
    best_passenger = min(
        passengers,
        key=lambda p: (
            abs(start[0] - p[0]) + abs(start[1] - p[1])
            + abs(p[0] - end[0]) + abs(p[1] - end[1])
        ),
    )
    return _manhattan_path(start, best_passenger) + _manhattan_path(best_passenger, end)


def _cross_one_river(start, end, river_y, bridge_x):
    """Route through a bridge without travelling along the river."""
    bridge = (bridge_x, river_y)
    path = _manhattan_path(start, bridge)

    # Leave the bridge perpendicular to the river before moving sideways.
    x, y = bridge
    if end[1] > river_y:
        path.append("U")
        y += 1
    else:
        path.append("D")
        y -= 1
    path.extend(_manhattan_path((x, y), end))
    return path


def level_7(start, end, river_y, bridge_x):
    """Cross the river at its bridge and reach the end."""
    return _cross_one_river(start, end, river_y, bridge_x)


def level_8(start, end, river_y, bridges):
    """Choose the bridge giving the shortest complete journey."""
    bridge_x = min(
        bridges,
        key=lambda x: (
            abs(start[0] - x) + abs(start[1] - river_y)
            + abs(x - end[0]) + abs(river_y - end[1])
        ),
    )
    return _cross_one_river(start, end, river_y, bridge_x)


def level_9(start, end, rivers):
    """Cross each river at its bridge, in the given order."""
    path = []
    current = tuple(start)

    for river_y, bridge_x in rivers:
        bridge = (bridge_x, river_y)

        # If we are on the previous river's bridge, first step off that
        # river in the direction of the next one.
        if current[1] < river_y:
            path.append("U")
            current = (current[0], current[1] + 1)
        elif current[1] > river_y:
            path.append("D")
            current = (current[0], current[1] - 1)

        path.extend(_manhattan_path(current, bridge))
        current = bridge

    # Leave the final bridge perpendicular to its river before heading
    # sideways towards the destination.
    if current[1] < end[1]:
        path.append("U")
        current = (current[0], current[1] + 1)
    else:
        path.append("D")
        current = (current[0], current[1] - 1)
    path.extend(_manhattan_path(current, end))
    return path


def level_10(start, passenger, end, rocks):
    """Pick up the passenger and reach the end without hitting rocks."""
    points = [tuple(start), tuple(passenger), tuple(end)] + [tuple(r) for r in rocks]
    bounds = _bounds(points)
    first = _shortest_path(start, passenger, rocks, bounds)
    second = _shortest_path(passenger, end, rocks, bounds)
    if first is None or second is None:
        return []
    return first + second
