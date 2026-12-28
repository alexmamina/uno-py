from tkinter import Toplevel, Tk, TOP, BOTTOM
from tkmacosx import Button as ColorfulButton
from ui.frames_and_labels import Label


class InfoPop(Toplevel):
    def __init__(self, parent: Tk, title: str, text: str):
        x = parent.winfo_width()
        y = parent.winfo_height()
        Toplevel.__init__(self, master=parent, height=150, width=200)
        self.title(title)
        self.config(bg="Ivory")
        self.geometry(f"+{round(x * 0.4)}+{round(y * 0.4)}")
        self.text = text
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        self.create_widgets()
        self.attributes("-topmost", True)
        self.grab_set()
        self.focus_set()
        self.focus()
        # wait.window ensures that calling function waits for the window to
        # close before the result is returned.
        # self.wait_window()

    def create_widgets(self):
        Label(self, text=self.text, font=("TkDefaultFont", 20), bg="Ivory").pack(side=TOP)
        btn = ColorfulButton(
            self,
            text="OK",
            width=180,
            height=40,
            bg="light blue",
            command=self.cancel,
            borderless=1,
        )
        btn.focus_set()
        self.bind("<Return>", self.cancel)

        btn.pack(side=BOTTOM)

    def cancel(self, *args):
        self.destroy()
