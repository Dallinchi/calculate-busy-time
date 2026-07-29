import json
import os
import random

from textual import on
from textual.app import App, ComposeResult
from textual import events
from textual.containers import Horizontal, Vertical
from textual.widgets import (
    Header,
    Footer,
    SelectionList,
    ListView,
    ListItem,
    Input,
    Label,
    DataTable,
    RichLog,
)
from textual.theme import Theme

from app.config import TIMESHEETS_PATH

ayu_dark_theme = Theme(
    name="ayu-dark",
    primary="#FFB454",  # Accent / Amber gold
    secondary="#5CCFE6",  # Cyan / Light blue
    accent="#FF7733",  # Orange / Warm tag
    background="#0F1419",  # Inky background
    surface="#14191F",  # Slightly lighter background for cards/panels
    panel="#191F26",  # Side panels / dialogs
    success="#7FD962",  # Green
    warning="#F51818",  # Red / Error
    error="#F51818",
    foreground="#E6B450",  # Мягкий желтовато-белый текст
    boost="#FFFFFF",  # Яркий белый для фокуса
)


class Store:
    def __init__(self):
        self.table_values = {}

    def get_timesheets_paths(self) -> list:
        return os.listdir(TIMESHEETS_PATH)

    def get_timesheets_links(self) -> dict:
        data = {}

        paths = self.get_timesheets_paths()
        paths.sort(reverse=True)

        for path in paths:
            name = path.split("_", 1)[1].removesuffix(".json")
            data[name] = path

        return data

    def get_timesheet(self, timesheet: str) -> dict:
        with open(os.path.join(TIMESHEETS_PATH, timesheet), "r") as file:
            data = json.load(file)

        self.table_values = data
        return data

    def get_timesheets(self, timesheets: list) -> dict:
        data = {}

        for timesheet in timesheets:
            with open(os.path.join(TIMESHEETS_PATH, timesheet), "r") as file:
                new = json.load(file)

            for app_id, value in new.items():
                total_time = value["time"]

                if app_id in data:
                    total_time += data[app_id]["time"]

                data[app_id] = {
                    **value,
                    "time": total_time,
                }

        self.table_values = data
        return data

    def format(self, data: dict, width: int) -> dict:
        def format_duration(seconds: int = 0) -> str:
            days, rem = divmod(seconds, 86400)
            hours, rem = divmod(rem, 3600)
            minutes, seconds = divmod(rem, 60)

            return f"{days:02}:{hours:02}:{minutes:02}:{seconds:02}"

        return {
            "title": (
                data["title"]
                if len(data["title"]) <= width
                else data["title"][: width - 3] + "..."
            ),
            "app_id": (
                data["app_id"]
                if len(data["app_id"]) <= 30
                else data["app_id"][:27] + "..."
            ),
            "time": format_duration(data["time"]),
        }


class CombiningLayoutsExample(App):
    
    CSS_PATH = "style.tcss"

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("f", "focus_input", "Search"),
        ("/", "focus_input", "Search"),
        ("a", "sort_by_appid", "Sort By AppID"),
        ("n", "sort_by_title", "Sort By Title"),
        ("t", "sort_by_time", "Sort By Time"),
    ]
    
    # width table columns
    APP_WIDTH = 20 # percent of table - 11 
    TITLE_WIDTH = 80 # percent of table - 11 
    TIME_WIDTH = 11

    SIDEBAR_WIDTH = 42

    store = Store()
    table: DataTable
    search: Input
    current_sorts: set = set()

    def fill_table(self, data: dict) -> None:
        self.table.clear(columns=False)

        for entry in data.values():
            timesheet = self.store.format(
                entry,
                int((self.size.width-self.SIDEBAR_WIDTH)/100*self.TITLE_WIDTH),
            )

            self.table.add_row(
                timesheet["app_id"],
                timesheet["title"],
                timesheet["time"],
            )

    def on_mount(self) -> None:
        self.register_theme(ayu_dark_theme)
        self.theme = "ayu-dark"

        self.table = self.query_one("#results", DataTable)
        self.search = self.query_one("#search", Input)

    def sort_reverse(self, sort_type: str):
        """Determine if `sort_type` is ascending or descending."""
        reverse = sort_type in self.current_sorts
        if reverse:
            self.current_sorts.remove(sort_type)
        else:
            self.current_sorts.add(sort_type)
        return reverse

    def action_sort_by_title(self) -> None:
        self.table.sort(
            "title",
            reverse=self.sort_reverse("title"),
        )

    def action_sort_by_time(self) -> None:
        self.table.sort(
            "time",
            reverse=self.sort_reverse("time"),
        )

    def action_sort_by_appid(self) -> None:
        self.table.sort(
            "app",
            reverse=self.sort_reverse("app"),
        )

    def action_focus_input(self) -> None:
        self.search.focus()

    def on_selection_list_selection_highlighted(
        self,
        event: SelectionList.SelectionHighlighted,
    ) -> None:
        data = self.store.get_timesheet(event.selection.value)
        self.fill_table(data)

    def on_selection_list_selected_changed(
        self,
        event: SelectionList.SelectedChanged,
    ) -> None:
        data = self.store.get_timesheets(
            event.selection_list.selected
        )

        self.fill_table(data)

    @on(Input.Changed)
    def on_key_search_pressed(self, event: Input.Changed) -> None:
        query = event.value.casefold()

        data = {
            key: value
            for key, value in self.store.table_values.items()
            if query in (
                f"{value['app_id']} {value['title']}"
            ).casefold()
        }

        self.fill_table(data)

    def compose(self) -> ComposeResult:
        with Horizontal(id="main"):
            yield SelectionList(
                *((date, path) for date, path in self.store.get_timesheets_links().items()),
                id="left",
            )

            with Vertical(id="right"):

                table = DataTable(id="results")
                table.cursor_type = "row"
                table.add_column("app", key="app", width=int((self.size.width-self.SIDEBAR_WIDTH)/100*self.APP_WIDTH))
                table.add_column("title", key="title", width=int((self.size.width-self.SIDEBAR_WIDTH)/100*self.TITLE_WIDTH))
                table.add_column("time", key="time", width=self.TIME_WIDTH)

                yield table

                yield Input(
                    placeholder="Search...",
                    id="search",
                )

        yield Footer()


if __name__ == "__main__":
    CombiningLayoutsExample().run()
