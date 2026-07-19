from time import sleep
import time
import subprocess
import os
import sys
import json
from optparse import OptionParser
from datetime import timedelta, datetime
import signal

from config import FILENAME

parser = OptionParser()
opts, args = parser.parse_args()

print("PID:", __import__("os").getpid())

def handler_save(signum, frame):
    timesheet.add(wm.get_target())

signal.signal(signal.SIGUSR1, handler_save)

class WM:
    def __init__(self, wm:str):
        self.wm = wm

    def get_target(self):
        wms = {
                "niri": self._niri
                }
        method = wms.get(self.wm)

        return method() if method else None

    def _niri(self) -> str:
        output = subprocess.run(["niri", "msg", "--json", "windows"], capture_output=True, text=True)
        windows = json.loads(output.stdout.strip())
        for window in windows:
            if window["is_focused"] == True:
                return window["title"]
        else:
            return ""

class Timesheet():
    def __init__(self):
        self.time_start = time.monotonic()
        self.current_target = ''
        self.targets = self.load()

    def load(self) -> dict:
        """Загружает цели и время из файла."""
        if os.path.exists(FILENAME):
            with open(FILENAME, 'r') as file:
                return json.load(file)
        return {}

    def save(self):
        """Сохраняет цели и время в файл."""
        temp_filename = FILENAME + '.tmp'
        with open(temp_filename, 'w') as file:
            json.dump(self.targets, file)
        os.replace(temp_filename, FILENAME) 

    def add(self, target:str):
        """Добавляет время к цели"""
        
        current_time = self.targets.get(self.current_target) or 0
        self.targets[self.current_target] = current_time + int(time.monotonic() - self.time_start)

        self.time_start = time.monotonic()
        self.save(self.targets)
        self.current_target = target

if __name__ == '__main__':
    sys.stdout.write("READY\n")
    sys.stdout.flush()
    
    timesheet = Timesheet()
    wm = WM(wm = args[0])

    while True:
        sleep(15)
        timesheet.add(wm.get_target())
