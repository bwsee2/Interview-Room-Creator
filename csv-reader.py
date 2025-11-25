import csv
from typing import Dict, Set
from models import Interviewer, Minute
from times import timeToNumber


def load_interviewers_from_csv(path: str) -> Dict[str, Interviewer]:
    interviewers: Dict[str, Interviewer] = {}

    with open(path, newline = '') as csvfile: #this is a function that opens the csv and accesses the lines
        spamreader = csv.DictReader(csvfile)
        for row in spamreader:  
            name = row['Name']
            times_str = row['Times']  
            slots: Set[Minute] = set()


#   input of times_str: "3:00 PM;3:30 PM;3:45 PM;4:30 PM;4:45 PM;5:00 PM" 
            for part in times_str.split(";"):
                part = part.strip()
                if not part:
                    continue
                slots.add(timeToNumber(part))
#   output of times: [900, 930, 945, 990, 1005, 1020]

            interviewers[name] = Interviewer(name=name, slots=slots)

    return interviewers

