from datetime import datetime
from pathlib import Path
import os

TIMESHEETS_PATH = os.path.join(os.path.dirname(__file__), "timesheets")
PID_FILE = os.path.join(os.path.dirname(__file__), "child_process.pid")

DATA_DIR = Path.home() / ".local" / "share" / "calculate-busy-time"
TIMESHEETS_PATH = DATA_DIR / "timesheets"
PID_FILE = DATA_DIR / "child_process.pid"

os.makedirs(TIMESHEETS_PATH, exist_ok=True)

get_timesheet_file = lambda: os.path.join(
    TIMESHEETS_PATH, f'timesheet_{datetime.now().strftime("%d.%m.%Y")}.json'
)
