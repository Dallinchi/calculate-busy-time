from datetime import datetime
import os

TIMESHEETS_PATH = os.path.join(os.path.dirname(__file__), "timesheets")
PID_FILE = os.path.join(os.path.dirname(__file__), "child_process.pid")

get_timesheet_file = lambda: os.path.join(
    TIMESHEETS_PATH, f'timesheet_{datetime.now().strftime("%d.%m.%Y")}.json'
)
