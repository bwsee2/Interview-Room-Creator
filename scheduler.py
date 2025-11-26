import random
from typing import Dict, Set, List, Tuple
from models import Interviewer

Minute = int
Schedule = Dict[int, List[Tuple[Minute, Minute, str]]]

def compute_schedule(
    interviewers: Dict[str, Interviewer],
    num_rooms: int,
    panel_size: int,
    slot_len: int,
    margin: int = 1,  # extra slots allowed above the ideal
) -> Schedule:
    """
    Streaming, global scheduler that tries to:
      - give each interviewer ~equal number of slots (proportional to capacity),
      - keep each interviewer in a single room,
      - give each interviewer one contiguous block (but block may end early for fairness),
      - fill each room with two interviewers per slot when possible,
      - introduce randomness among equally underloaded candidates.
    """

    names = list(interviewers.keys())
    if not names:
        return {r: [] for r in range(num_rooms)}

    # 1) Collect all distinct time slots across all interviewers
    all_slots_set: Set[Minute] = set()
    for iv in interviewers.values():
        all_slots_set |= iv.slots
    if not all_slots_set:
        return {r: [] for r in range(num_rooms)}

    all_slots = sorted(all_slots_set)

    # 2) Compute proportional target slots per interviewer
    num_seats = num_rooms * panel_size
    total_slots = len(all_slots)
    total_capacity = num_seats * total_slots  # total seat-slots
    n_people = len(names)

    ideal_slots = max(1, total_capacity // n_people)
    max_slots_per_person = ideal_slots + margin

    # 3) Per-person state
    assigned_count: Dict[str, int] = {name: 0 for name in names}
    room_of: Dict[str, Optional[int]] = {name: None for name in names}
    has_started: Dict[str, bool] = {name: False for name in names}
    finished: Dict[str, bool] = {name: False for name in names}

    # 4) Per-seat state
    current: List[List[Optional[str]]] = [
        [None] * panel_size for _ in range(num_rooms)
    ]
    block_start: List[List[Optional[Minute]]] = [
        [None] * panel_size for _ in range(num_rooms)
    ]

    schedule: Schedule = {r: [] for r in range(num_rooms)}

    def is_available(name: str, t: Minute) -> bool:
        return t in interviewers[name].slots

    def end_block(room: int, seat: int, t: Minute):
        person = current[room][seat]
        start = block_start[room][seat]
        if person is not None and start is not None and start < t:
            schedule[room].append((start, t, person))
        if person is not None:
            finished[person] = True
        current[room][seat] = None
        block_start[room][seat] = None

    def has_underloaded_candidate_for_room(
        room: int,
        t: Minute,
        seated_now: Set[str],
        load_threshold: int,
    ) -> bool:
        """
        Is there someone for this room/time with strictly fewer assigned slots?
        Used to decide if we can fairly end a current block early.
        """
        for name in names:
            if finished[name]:
                continue
            if name in seated_now:
                continue
            if assigned_count[name] >= load_threshold:
                continue
            if not is_available(name, t):
                continue
            if room_of[name] is not None and room_of[name] != room:
                continue
            return True
        return False

    # 5) Sweep through all time slots
    for t in all_slots:
        # STEP 1: continue or end current occupants
        seated_now: Set[str] = set()

        for r in range(num_rooms):
            for s in range(panel_size):
                person = current[r][s]
                if person is None:
                    continue

                # Compute current block length in slots so far
                start = block_start[r][s]
                if start is not None:
                    block_len_slots = (t - start) // slot_len
                else:
                    block_len_slots = 0

                # Basic “hard” reasons to end block
                must_end = (
                    not is_available(person, t)
                    or assigned_count[person] >= max_slots_per_person
                    or finished[person]
                )

                if must_end:
                    end_block(r, s, t)
                    continue

                # Optional early end for fairness:
                # if they already have at least ideal_slots, and they've worked
                # at least a couple of slots in this block, and there exists
                # someone with strictly fewer slots that could sit in this room
                # at time t, then free this seat.
                if (
                    assigned_count[person] >= ideal_slots
                    and block_len_slots >= 2
                    and has_underloaded_candidate_for_room(
                        room=r,
                        t=t,
                        seated_now=seated_now,
                        load_threshold=assigned_count[person],
                    )
                ):
                    end_block(r, s, t)
                    continue

                # Otherwise, they stay in the seat at time t
                seated_now.add(person)

        # STEP 2: fill empty seats at time t
        for r in range(num_rooms):
            for s in range(panel_size):
                if current[r][s] is not None:
                    continue  # already occupied

                candidates: List[str] = []
                for name in names:
                    if finished[name]:
                        continue
                    if name in seated_now:
                        continue
                    if assigned_count[name] >= max_slots_per_person:
                        continue
                    if not is_available(name, t):
                        continue
                    if room_of[name] is not None and room_of[name] != r:
                        continue
                    candidates.append(name)

                if not candidates:
                    continue

                # RANDOMIZED FAIR PICK:
                # 1) find minimal assigned_count among candidates,
                # 2) randomly choose among those tied.
                min_load = min(assigned_count[nm] for nm in candidates)
                least_loaded = [nm for nm in candidates if assigned_count[nm] == min_load]
                best = random.choice(least_loaded)

                # Start/continue their block in this seat
                current[r][s] = best
                if not has_started[best]:
                    block_start[r][s] = t
                    has_started[best] = True
                elif block_start[r][s] is None:
                    block_start[r][s] = t

                room_of[best] = r
                seated_now.add(best)

        # STEP 3: increment assigned_count for everyone seated at this slot
        for name in seated_now:
            assigned_count[name] += 1

    # 6) Close any blocks still open at the end
    if all_slots:
        final_time = all_slots[-1] + slot_len
        for r in range(num_rooms):
            for s in range(panel_size):
                person = current[r][s]
                start = block_start[r][s]
                if person is not None and start is not None and start < final_time:
                    schedule[r].append((start, final_time, person))

    return schedule

def print_schedule(schedule, slot_len):
    from itertools import groupby

    # First collect ALL time slots across all rooms
    all_slots = sorted({
        start
        for blocks in schedule.values()
        for (start, end, _) in blocks
        for start in range(start, end, slot_len)
    })

    # Helper to convert minutes → "H:MM AM/PM"
    def minutes_to_str(minutes):
        hour = minutes // 60
        minute = minutes % 60
        mer = "AM"
        if hour >= 12:
            mer = "PM"
        if hour == 0:
            hour = 12
        elif hour > 12:
            hour -= 12
        return f"{hour}:{minute:02d} {mer}"

    # Build a lookup: (room, slot) → list of interviewers
    slot_assignments = {}

    for room, blocks in schedule.items():
        for (start, end, name) in blocks:
            t = start
            while t < end:
                slot_assignments.setdefault((room, t), []).append(name)
                t += slot_len

    # PRINTING
    for room in sorted(schedule.keys()):
        print(f"\n=== ROOM {room+1} ===")

        for t in all_slots:
            # Get the people in this room at time t
            people = slot_assignments.get((room, t), [])

            time_str = minutes_to_str(t)
            if people:
                people_str = ", ".join(people)
            else:
                people_str = "(empty)"

            print(f"{time_str}: {people_str}")