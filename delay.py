from time import sleep
import time
import subprocess
import os
import sys
import json
from optparse import OptionParser
from datetime import timedelta, datetime
import signal

from config import get_timesheet_file

parser = OptionParser()
opts, args = parser.parse_args()

print("PID:", __import__("os").getpid())

def handler_save(signum, frame):
    timesheet.add(wm)

signal.signal(signal.SIGUSR1, handler_save)

class Niri:
    def _niri_windows(self) -> dict:
        output = subprocess.run(["niri", "msg", "--json", "windows"], capture_output=True, text=True)
        windows = json.loads(output.stdout.strip())

        return windows

    def get_window_title(self) -> str:
        for window in self._niri_windows():
            if window["is_focused"] == True:
                return window["title"]
        else:
            return ""

    def get_window_appid(self) -> str:
        for window in self._niri_windows():
            if window["is_focused"] == True:
                return window["app_id"]
        else:
            return ""

class WM:
    def __new__(self, wm:str):
        wms = {
                "niri": Niri
        }

        try:
            wm = wms[wm]
            return wm()
        except KeyError as e:
            raise ValueError(f"Unsupported wm: {wm}") from e
            
class Timesheet():
    def __init__(self):
        self.time_start = time.monotonic()
        # TODO: Это нужно перенести в класс WM, а для этого, нужен интерфейс WM!
        self.current_target = ''
        self.current_appid = ''
        self.targets = self.load()

    def load(self) -> dict:
        """Загружает цели и время из файла."""

        filename = get_timesheet_file()

        if os.path.exists(filename):
            with open(filename, 'r') as file:
                return json.load(file)
        return {}

    def save(self):
        """Сохраняет цели и время в файл."""
        
        filename = get_timesheet_file()
        temp_filename = filename + '.tmp'
        
        # Обновляем словарь, когда идет запись в новый файл
        if not os.path.exists(filename):
            self.targets = {}
            
        with open(temp_filename, 'w') as file:
            json.dump(self.targets, file)
        os.replace(temp_filename, filename) 

    # TODO: wm пока только одна, но в будущем тут нужно вписать интерфейс!
    def add(self, wm: Niri):
        """Добавляет цель в хранилище"""

        if self.current_target:
            if not self.targets.get(self.current_target):
                self.targets[self.current_target] = {}
                
            current_time = self.targets[self.current_target].get("time") or 0
        
            self.targets[self.current_target] = {
                "time": current_time + int(time.monotonic() - self.time_start),
                "title": self.current_target,
                "app_id": self.current_appid,
                }
            
        self.time_start = time.monotonic()
        self.current_target = wm.get_window_title() 
        self.current_appid = wm.get_window_appid()

        self.save()

if __name__ == '__main__':
    sys.stdout.write("READY\n")
    sys.stdout.flush()
    
    timesheet = Timesheet()
    wm = WM(wm = args[0])

    while True:
        sleep(15)
        timesheet.add(wm)
