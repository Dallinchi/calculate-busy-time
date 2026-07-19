from datetime import datetime
import os

FILENAME = os.path.join(os.path.dirname(__file__), "timesheets", f'timesheet_{datetime.now().strftime("%d.%m.%Y")}.json')
PID_FILE = os.path.join(os.path.dirname(__file__), 'child_process.pid')
