import tkinter as tk
from tkinter import ttk

from backend import get_machine_cash

from .theme import (
    ACCENT,
    ACCENT_DARK,
    BG,
    CARD,
    DANGER,
    DANGER_DARK,
    INK,
    KEY_BG,
    KEY_HOVER,
    LINE,
    MUTED,
    SOFT,
    SUCCESS,
    rupiah,
    ui_font,
)


def make_card(parent):
    return tk.Frame(
        parent, bg=CARD, highlightbackground=LINE, highlightthickness=1, bd=0
    )


def make_button(parent, text, command, style="primary", font=None, anchor="center"):
    palette = {
        "primary": (ACCENT, "#ffffff", ACCENT_DARK),
        "dark": (KEY_BG, "#ffffff", KEY_HOVER),
        "light": (SOFT, INK, "#e4eaf4"),
        "success": (SUCCESS, "#ffffff", "#0b7f59"),
        "danger": ("#fdecec", DANGER, "#fbdada"),
        "danger_solid": (DANGER, "#ffffff", DANGER_DARK),
    }
    background, foreground, hover = palette[style]
    button = tk.Button(
        parent,
        text=text,
        command=command,
        bg=background,
        fg=foreground,
        activebackground=hover,
        activeforeground=foreground,
        relief="flat",
        bd=0,
        highlightthickness=0,
        cursor="hand2",
        font=font or ui_font(11, "bold"),
        anchor=anchor,
        padx=16,
        pady=9,
    )
    button.bind("<Enter>", lambda event: button.configure(bg=hover))
    button.bind("<Leave>", lambda event: button.configure(bg=background))
    return button


def build_topbar(parent, title, back_command=None):
    bar = tk.Frame(parent, bg=BG)
    bar.pack(fill="x", padx=28, pady=(20, 12))
    if back_command is not None:
        make_button(bar, "\u2190  Kembali", back_command, style="light").pack(
            side="left", padx=(0, 14)
        )
    tk.Label(bar, text=title, bg=BG, fg=INK, font=ui_font(18, "bold")).pack(side="left")
    return bar


def create_cash_chip(parent):
    return tk.Label(
        parent,
        text=f"Saldo kas mesin  {rupiah(get_machine_cash())}",
        bg=SOFT,
        fg=MUTED,
        font=ui_font(10, "bold"),
        padx=14,
        pady=8,
    )


def setup_styles(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        "Vending.Treeview",
        background=CARD,
        fieldbackground=CARD,
        foreground=INK,
        borderwidth=0,
        rowheight=32,
        font=ui_font(10),
    )
    style.configure(
        "Vending.Treeview.Heading",
        background=SOFT,
        foreground=MUTED,
        relief="flat",
        font=ui_font(9, "bold"),
        padding=(10, 9),
    )
    style.map("Vending.Treeview.Heading", background=[("active", SOFT)])
    style.map(
        "Vending.Treeview",
        background=[("selected", "#e7eeff")],
        foreground=[("selected", INK)],
    )
    style.configure(
        "Vending.Vertical.TScrollbar",
        background="#c9d2e0",
        troughcolor=SOFT,
        bordercolor=SOFT,
        arrowcolor=MUTED,
    )


def build_table(parent, columns, height=8):
    container = tk.Frame(parent, bg=CARD)
    tree = ttk.Treeview(
        container,
        columns=[column[0] for column in columns],
        show="headings",
        height=height,
        style="Vending.Treeview",
        selectmode="browse",
    )
    for key, title, width, anchor in columns:
        tree.heading(key, text=title, anchor=anchor)
        tree.column(
            key,
            width=width,
            anchor=anchor,
            stretch=(key in ("name", "items")),
        )
    tree.tag_configure("low", foreground="#b57a00")
    tree.tag_configure("empty", foreground="#c04a4a")
    scrollbar = ttk.Scrollbar(
        container, orient="vertical", command=tree.yview, style="Vending.Vertical.TScrollbar"
    )
    tree.configure(yscrollcommand=scrollbar.set)
    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    return container, tree


def fill_product_table(tree, products):
    tree.delete(*tree.get_children())
    for product in products:
        if product["stock"] == 0:
            tag = "empty"
        elif product["stock"] <= 2:
            tag = "low"
        else:
            tag = ""
        tree.insert(
            "",
            "end",
            iid=str(product["id"]),
            values=(
                product["code"],
                product["name"],
                rupiah(product["price"]),
                product["stock"],
            ),
            tags=(tag,) if tag else (),
        )


def fill_history_table(tree, transactions):
    tree.delete(*tree.get_children())
    for transaction in transactions:
        tree.insert(
            "",
            "end",
            values=(
                transaction["created_at"],
                transaction["items"],
                rupiah(transaction["total"]),
                rupiah(transaction["paid"]),
                rupiah(transaction["change_amount"]),
            ),
        )


def show_dialog(parent, title, message, confirm=False, yes_text="Ya", no_text="Tidak"):
    dialog = tk.Toplevel(parent)
    dialog.title(title)
    dialog.configure(bg="#b9c4d6")
    dialog.resizable(False, False)
    dialog.transient(parent.winfo_toplevel())
    dialog.grab_set()
    answer = {"value": False}

    card = tk.Frame(dialog, bg=CARD)
    card.pack(fill="both", expand=True, padx=1, pady=1)

    tk.Label(
        card, text=title, bg=CARD, fg=INK, font=ui_font(14, "bold")
    ).pack(anchor="w", padx=26, pady=(24, 6))
    tk.Label(
        card,
        text=message,
        bg=CARD,
        fg=MUTED,
        font=ui_font(11),
        wraplength=380,
        justify="left",
    ).pack(anchor="w", padx=26, pady=(0, 20))

    footer = tk.Frame(card, bg=CARD)
    footer.pack(fill="x", padx=26, pady=(0, 22))

    def accept():
        answer["value"] = True
        dialog.destroy()

    if confirm:
        make_button(footer, yes_text, accept, style="primary").pack(side="right")
        make_button(footer, no_text, dialog.destroy, style="light").pack(
            side="right", padx=(0, 8)
        )
    else:
        make_button(footer, "OK", dialog.destroy, style="primary").pack(side="right")

    root = parent.winfo_toplevel()
    root.update_idletasks()
    x = root.winfo_rootx() + (root.winfo_width() - dialog.winfo_width()) // 2
    y = root.winfo_rooty() + (root.winfo_height() - dialog.winfo_height()) // 3
    dialog.geometry(f"+{max(x, 0)}+{max(y, 0)}")
    dialog.wait_window()
    return answer["value"]


def show_info(parent, title, message):
    show_dialog(parent, title, message, confirm=False)


def ask_confirmation(parent, title, message, yes_text="Ya", no_text="Tidak"):
    return show_dialog(
        parent, title, message, confirm=True, yes_text=yes_text, no_text=no_text
    )
