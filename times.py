def timeToNumber(time : str) -> int:
    time = time.strip()
    clock, meridiem = time.split(" ")
    hour, min = clock.split(":")
    hour = int(hour)
    min = int(hour)

    if meridiem == "AM" and hour == 12:
        hour = 0
    if meridiem == "PM" and hour != 12:
        hour += 12

    return hour * 60 + min

def numberToTime(time: int) -> str:
    hour = time // 60 
    minutes = time % 60
    merdiem = "AM"

    if hour >= 12:
        meridiem = "PM"
    if hour == 0:
        hour = 12
    if hour > 12:
        hour -= 12
    return f"{hour}:{minutes:02d} {meridiem}"
