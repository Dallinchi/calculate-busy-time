import os
import signal
import subprocess
import sys
from optparse import OptionParser

from app.config import PID_FILE
from app.tui import app


def read_pid() -> int | None:
    try:
        with open(PID_FILE) as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return None


def write_pid(pid: int) -> None:
    with open(PID_FILE, "w") as f:
        f.write(str(pid))


def notify_process(pid: int) -> bool:
    try:
        os.kill(pid, signal.SIGUSR1)
        return True
    except (ProcessLookupError, OSError):
        return False


def start_timesheet(wm: str) -> int:
    child = os.path.join(os.path.dirname(__file__), "timesheet.py")

    process = subprocess.Popen(
        [sys.executable, child, wm],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    )

    # Ждем завершения инициализации
    process.stdout.readline()

    write_pid(process.pid)
    return process.pid


def main():
    parser = OptionParser()
    _, args = parser.parse_args()

    if not args:
        app.CombiningLayoutsExample().run()
        return 0

    wms = ["niri"]
    if args[0] in wms:
        wm = args[0]
    else:
        raise ValueError(f"Unsupported wm: {args[0]}")

    pid = read_pid()

    if pid and notify_process(pid):
        return

    start_timesheet(wm)


if __name__ == "__main__":
    main()
