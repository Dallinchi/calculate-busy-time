import json
import os
import random

from textual import on
from textual.app import App, ComposeResult
from textual import events
from textual.containers import Horizontal, Vertical
from textual.widgets import Header, SelectionList, ListView, ListItem, Input, Label, DataTable, RichLog
from textual.theme import Theme

from config import TIMESHEETS_PATH

ayu_dark_theme = Theme(
    name="ayu-dark",
    primary="#FFB454",      # Accent / Amber gold
    secondary="#5CCFE6",    # Cyan / Light blue
    accent="#FF7733",       # Orange / Warm tag
    background="#0F1419",   # Inky background
    surface="#14191F",      # Slightly lighter background for cards/panels
    panel="#191F26",        # Side panels / dialogs
    success="#7FD962",      # Green
    warning="#F51818",      # Red / Error
    error="#F51818",

    foreground="#E6B450",   # Мягкий желтовато-белый текст
    boost="#FFFFFF",        # Яркий белый для фокуса
)

class Store:
    def __init__(cls):
        cls.table_values = {}
   
    @classmethod
    def get_timesheets_paths(cls) -> list:
        return os.listdir(TIMESHEETS_PATH)
    
    @classmethod
    def get_timesheets_links(cls) -> list:
        data = {}
        for i in cls.get_timesheets_paths():
            data[f"{i.split("_", 1)[1].removesuffix(".json")}"] = i
        return data

    @classmethod
    def get_timesheet(cls, timesheet: str) -> dict:
        with open(os.path.join(TIMESHEETS_PATH, f'{timesheet}'), 'r') as file:
            data = json.load(file)
            cls.table_values = data
            return data
        
    @classmethod
    def get_timesheets(cls, timesheets: list) -> dict:
        data = {}
        for timesheet in timesheets:
            with open(os.path.join(TIMESHEETS_PATH, f'{timesheet}'), 'r') as file:
                new = json.load(file)
                
            # Складываем время
            for i, value in new.items():
                time = value["time"]
                
                if data.get(i):
                    time += data[i]["time"]
                    
                data[i] = value
                data[i]["time"] = time
        
        cls.table_values = data
        return data

    @classmethod
    def format(cls, data: dict, width:int):
        def format_duration(seconds: int = 0) -> str:
            days, rem = divmod(seconds, 86400)
            hours, rem = divmod(rem, 3600)
            minutes, seconds = divmod(rem, 60)

            return f"{days:02}:{hours:02}:{minutes:02}:{seconds:02}"

        result = {}
        result["title"] = data["title"] if len(data["title"]) <= width else data["title"][:width-3] + "..."
        result["app_id"] = data["app_id"] if len(data["app_id"]) <= 20 else data["app_id"][17] + "..."
        result["time"] = format_duration(data["time"])

        return result

class CombiningLayoutsExample(App):
    CSS_PATH = "example-1.tcss"

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("f", "focus_input", "Search"),
        ("/", "focus_input", "Search"),
    ]
    
    def on_mount(self) -> None:
        self.register_theme(ayu_dark_theme)  
        self.theme = "ayu-dark"
    
    # Количество символов/ширина колонны таблицы с именем окна
    def get_column_width(self):
        self_width = self.size.width if self.size.width <=180 else 180
        sidebar_width = int((self_width/100*25)+20+11+10) # Ширина сайдбара и отступы
        return self_width-sidebar_width

    def alignment_table(self, table):
        table.add_row(
            " "*20,
            " "*(self.get_column_width()),
            " "*11,
        ) # Выравнивание колон 
        
    def action_focus_input(self) -> None:
        # Находим виджет по ID и передаем ему фокус
        self.query_one("#search").focus()

    def on_selection_list_selection_highlighted(
        self,
        event: SelectionList.SelectionHighlighted,
    ) -> None:
        table = self.query_one("#results", DataTable)
        table.clear(columns=False)
        
        data = Store.get_timesheet(event.selection.value)
        for _timesheet in data.values():
            timesheet = Store.format(_timesheet, self.get_column_width())

            table.add_row(f"{timesheet["app_id"]}", f"{timesheet["title"]}", f"{timesheet["time"]}")
            
        self.alignment_table(table)

    def on_selection_list_selected_changed(
        self,
        event: SelectionList.SelectedChanged,
    ) -> None:
        table = self.query_one("#results", DataTable)
        table.clear(columns=False)
        
        data = Store.get_timesheets(event.selection_list.selected)
        for _timesheet in data.values():
            timesheet = Store.format(_timesheet, self.get_column_width())
            table.add_row(f"{timesheet["app_id"]}", f"{timesheet["title"]}", f"{timesheet["time"]}")

        self.alignment_table(table)

    @on(Input.Changed)
    def on_key_search_pressed( self, event: Input.Changed) -> None:
        table = self.query_one("#results", DataTable)
        data = Store.table_values
        table.clear(columns=False)

        for _timesheet in data.values():
            timesheet = Store.format(_timesheet, self.get_column_width())
            if event.value in f"{timesheet['app_id']} {timesheet['title']}":
                table.add_row(f"{timesheet["app_id"]}", f"{timesheet["title"]}", f"{timesheet["time"]}")

        self.alignment_table(table)

    def compose(self) -> ComposeResult:
        with Horizontal(id="main"):
            yield SelectionList(
                *((date, path) for date, path in Store.get_timesheets_links().items()),
                id="left",
            )

            with Vertical(id="right"):

                table = DataTable(id="results")
                table.cursor_type = "row"
                table.add_column("app")
                table.add_column("title")
                table.add_column("time")
                
                self.alignment_table(table)
                yield table

                yield Input(
                    placeholder="Search...",
                    id="search",
                )


if __name__ == "__main__":
    CombiningLayoutsExample().run()
