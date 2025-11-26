# test_schedule.py
#
# This file is just a driver to:
#  1) load interviewers + availability from a CSV
#  2) compute the room schedule
#  3) print the schedule by room and time slot
from csvReader import load_interviewers_from_csv
from scheduler import compute_schedule
from scheduler import print_schedule


def main():
    # 1. Load raw availability from your CSV
    #
    # CSV should have at least:
    #   Name, Times
    # where Times is like:
    #   "3:00 PM;3:30 PM;3:45 PM;4:30 PM;4:45 PM;5:00 PM"
    #
    # Your parser should convert this into:
    #   name -> Interviewer(name, slots={minute values})


    # 2. Configure the scheduling parameters
    #
    # For your actual club:
    #   - 6 rooms
    #   - 2 interviewers per room (panel_size)
    #   - fixed slot length (e.g. 30 minutes)
    #   - small fairness margin (how much above ideal load is allowed)
    num_rooms = 6
    panel_size = 2
    slot_len = 15  # minutes
    margin = 4     # tweak if needed

    csv_path = "form.csv"  # change if your file has a different name/location
    interviewers = load_interviewers_from_csv(csv_path, slot_len)

    # 3. Compute the schedule
    schedule = compute_schedule(
        interviewers=interviewers,
        num_rooms=num_rooms,
        panel_size=panel_size,
        slot_len=slot_len,
        margin=margin,
    )

    # 4. Print the schedule by room and time slot
    print_schedule(schedule, slot_len)


if __name__ == "__main__":
    main()