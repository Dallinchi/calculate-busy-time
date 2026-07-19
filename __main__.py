import os
import signal
import subprocess
import sys
from optparse import OptionParser

from config import PID_FILE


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


def start_delay(wm: str) -> int:
    child = os.path.join(os.path.dirname(__file__), "delay.py")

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
        parser.error("window manager is required")

    wm = args[0]

    pid = read_pid()

    if pid and notify_process(pid):
        return

    start_delay(wm)


if __name__ == "__main__":
    main()
