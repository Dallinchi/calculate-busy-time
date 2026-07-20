from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Header, SelectionList, ListView, ListItem, Input, Label, DataTable


class CombiningLayoutsExample(App):
    CSS_PATH = "example-1.tcss"

    BINDINGS = [
        ("q", "quit", "Quit"),
    ]
    
    # TODO: сделать свою крутую тему!
    
    # def on_mount(self) -> None:
    #     self.theme = "nord"

    def compose(self) -> ComposeResult:
        yield Header()

        with Horizontal(id="main"):
            files = [
                "main.py",
                "utils.py",
                "config.json",
                "README.md",
            ]

            yield SelectionList(
                *((name, name) for name in files*29),
                id="left",
            )

            with Vertical(id="right"):

                table = DataTable(id="results")
                table.cursor_type = "row"
                table.add_column("app")
                table.add_column("title")
                table.add_column("time")

                self_width = self.size.width if self.size.width <=180 else 180
                test = int((self_width/100*25) + 10) # Ширина сайдбара и отступы

                table.add_row(
                    " "*20,
                    " "*(self_width-20-11-test),
                    " "*11,
                ) # Выравнивание колон 
                
                table.add_row(
                        f"{self.size.width}",
                        f"{(self_width-20-11-test)}",
                        f"{test}"
                        )

                table.add_row(
                    "Firefox",
                    "Open browser",
                    "12:30:23:12",
                )
                #
                # for i in range(4): 
                #     table.add_row(
                #         "VS Code " + str(i),
                #         "Editing project",
                #         "13:15",
                #     )
                yield table

                yield Input(
                    placeholder="Search...",
                    id="search",
                )


if __name__ == "__main__":
    CombiningLayoutsExample().run()
