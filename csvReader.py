import csv
from typing import Dict, Set
from models import Interviewer, Minute
from times import timeToNumber
import scheduler


def load_interviewers_from_csv(path: str, slot_len: int) -> Dict[str, Interviewer]:
    interviewers: Dict[str, Interviewer] = {}

    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["Name"].strip()
            times_str = row["Times"]

            slots = parse_times_field(times_str, slot_len)
            interviewers[name] = Interviewer(name=name, slots=slots)

    return interviewers


def expand_interval(interval_str: str, slot_len: int) -> Set[Minute]:
    """
    '3:00 PM-4:00 PM' + slot_len=15 ->
        {900, 915, 930, 945}
    """
    interval_str = interval_str.strip()
    if not interval_str:
        return set()

    start_str, end_str = [p.strip() for p in interval_str.split("-")]
    start = timeToNumber(start_str)
    end = timeToNumber(end_str)

    if end <= start:
        # You could raise an error here instead if you prefer.
        return set()

    slots = set()
    t = start
    # Only use full slots; if the interval isn't divisible,
    # the extra minutes at the end are ignored.
    while t + slot_len <= end:
        slots.add(t)
        t += slot_len

    return slots

def parse_times_field(times_str: str, slot_len: int) -> Set[Minute]:
    """
    Example:
      '3:00 PM-4:00 PM; 5:00 PM-6:00 PM'
    with slot_len = 15
    ->
      {900, 915, 930, 945, 1020, 1035, 1050, 1065}
    """
    if not times_str:
        return set()

    parts = times_str.split(";")
    all_slots: Set[Minute] = set()

    for part in parts:
        part = part.strip()
        if not part:
            continue

        # Expecting 'start-end' format for each part
        if "-" in part:
            all_slots |= expand_interval(part, slot_len)
        else:
            # Optional: support single time meaning a single slot
            # e.g. '3:00 PM' means just that one slot
            all_slots.add(timeToNumber(part))

    return all_slots
