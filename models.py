from dataclasses import dataclass
from typing import List, Dict, Set, Tuple


Minute = int  # alias for readability

@dataclass
class Interviewer:
    name: str
    slots: Set[Minute]  # or List[Minute]

# Schedule represented as:
# room_id -> list of (start_minute, end_minute, interviewer_name)
Schedule = Dict[int, List[Tuple[Minute, Minute, str]]]