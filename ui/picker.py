from tkinter import Toplevel, Tk
from tkmacosx import Button as ColorfulButton
from ui.frames_and_labels import Frame, Label


class Picker(Toplevel):
    def __init__(self, parent: Tk, title: str, question: str, options: list[str]):
        x = parent.winfo_width()
        y = parent.winfo_height()
        Toplevel.__init__(
            self,
            master=parent,
            bg="ivory",
            height=round(y * 0.2),
            width=round(x * 0.3))
        self.title(title)
        self.question = question
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.cancel)
        self.options = options
        self.result = "_"
        self.attributes("-topmost", "true")
        self.create_widgets(title)
        self.geometry(f"+{round(x * 0.4)}+{round(y * 0.4)}")
        self.grab_set()
        # wait.window ensures that calling function waits for the window to
        # close before the result is returned.
        self.wait_window()

    def create_widgets(self, title: str):
        frm_question = Frame(self, border_width=0)
        Label(frm_question, text=self.question).grid()
        frm_question.grid(row=1)
        frm_buttons = Frame(self, border_width=0)
        frm_buttons.grid(row=2)
        column = 0
        for option in self.options:
            btn = ColorfulButton(
                frm_buttons,
                text=option,
                command=lambda x=option: self.set_option(x),
                # Set button's colour for easier selection, but not when we're selecting people
                bg=option if "color" in title else "white",
                borderless=1,
            )
            btn.grid(column=column, row=0)
            column += 1

    def set_option(self, option_selected: str):
        self.result = option_selected
        self.destroy()

    def cancel(self):
        self.result = self.options[0]
        self.destroy()
