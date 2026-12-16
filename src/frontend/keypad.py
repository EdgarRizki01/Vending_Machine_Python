import tkinter as tk

from .theme import CARD, KEY_BG, KEY_HOVER, ui_font


class Keypad(tk.Frame):
    def __init__(self, parent, on_digit, on_clear, on_confirm):
        super().__init__(parent, bg=CARD)
        keys = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#")
        for index, key in enumerate(keys):
            row, column = divmod(index, 3)
            if key == "*":
                command = on_clear
            elif key == "#":
                command = on_confirm
            else:
                command = lambda digit=key: on_digit(digit)
            button = tk.Button(
                self,
                text=key,
                command=command,
                bg=KEY_BG,
                fg="#ffffff",
                activebackground=KEY_HOVER,
                activeforeground="#ffffff",
                relief="flat",
                bd=0,
                highlightthickness=0,
                cursor="hand2",
                font=ui_font(15, "bold"),
            )
            button.grid(row=row, column=column, sticky="nsew", padx=4, pady=4, ipady=7)
            button.bind(
                "<Enter>", lambda event, widget=button: widget.configure(bg=KEY_HOVER)
            )
            button.bind(
                "<Leave>", lambda event, widget=button: widget.configure(bg=KEY_BG)
            )
        for column in range(3):
            self.columnconfigure(column, weight=1)
        for row in range(4):
            self.rowconfigure(row, weight=1)
