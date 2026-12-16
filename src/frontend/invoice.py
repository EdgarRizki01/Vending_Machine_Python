import tkinter as tk

from .theme import CARD, INK, LINE, MUTED, SOFT, SUCCESS, rupiah, ui_font
from .widgets import make_button


class InvoiceDialog(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.title("Invoice")
        self.configure(bg=LINE)
        self.resizable(False, False)
        self.transient(app)
        self.protocol("WM_DELETE_WINDOW", self.close)

        order = app.last_order or {
            "items": "-",
            "total": 0,
            "paid": 0,
            "change": 0,
            "time": "-",
        }

        card = tk.Frame(self, bg=CARD)
        card.pack(fill="both", expand=True, padx=1, pady=1)
        inner = tk.Frame(card, bg=CARD)
        inner.pack(padx=30, pady=26)

        badge = tk.Label(
            inner,
            text="\u2713",
            bg="#e7f8f1",
            fg=SUCCESS,
            font=ui_font(22, "bold"),
            width=3,
            height=1,
        )
        badge.pack(anchor="w")
        tk.Label(
            inner, text="Transaksi Berhasil", bg=CARD, fg=INK, font=ui_font(22, "bold")
        ).pack(anchor="w", pady=(14, 2))
        tk.Label(
            inner,
            text="Terima kasih, silakan ambil produk dan kembalian Anda.",
            bg=CARD,
            fg=MUTED,
            font=ui_font(10),
        ).pack(anchor="w")

        summary = tk.Frame(inner, bg=SOFT)
        summary.pack(fill="x", pady=(20, 18))
        tk.Label(
            summary,
            text="TOTAL BELANJA",
            bg=SOFT,
            fg=MUTED,
            font=ui_font(9, "bold"),
        ).pack(anchor="w", padx=18, pady=(14, 0))
        tk.Label(
            summary,
            text=rupiah(order["total"]),
            bg=SOFT,
            fg=INK,
            font=ui_font(30, "bold"),
        ).pack(anchor="w", padx=18, pady=(0, 10))

        divider = tk.Frame(summary, bg=LINE, height=1)
        divider.pack(fill="x", padx=18, pady=(0, 8))

        change_row = tk.Frame(summary, bg=SOFT)
        change_row.pack(fill="x", padx=18, pady=(0, 14))
        tk.Label(
            change_row, text="Kembalian", bg=SOFT, fg=MUTED, font=ui_font(10)
        ).pack(side="left")
        tk.Label(
            change_row,
            text=rupiah(order["change"]),
            bg=SOFT,
            fg=SUCCESS,
            font=ui_font(15, "bold"),
        ).pack(side="right")

        details = tk.Frame(inner, bg=CARD)
        details.pack(fill="x")
        self.add_detail(details, 0, "Produk", order["items"], wraplength=300)
        self.add_detail(details, 1, "Uang dibayar", rupiah(order["paid"]))
        self.add_detail(details, 2, "Waktu", order["time"])

        buttons = tk.Frame(inner, bg=CARD)
        buttons.pack(fill="x", pady=(22, 0))
        make_button(buttons, "Beli Lagi", self.close, style="primary").pack(side="left")
        make_button(buttons, "Keluar", self.exit_app, style="danger").pack(side="right")

        self.update_idletasks()
        width = 500
        height = self.winfo_reqheight()
        x = app.winfo_rootx() + (app.winfo_width() - width) // 2
        y = app.winfo_rooty() + (app.winfo_height() - height) // 3
        self.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")
        self.grab_set()

    def add_detail(self, parent, row, label, value, wraplength=0):
        tk.Label(
            parent, text=label, bg=CARD, fg=MUTED, font=ui_font(10)
        ).grid(row=row, column=0, sticky="w", pady=3)
        tk.Label(
            parent,
            text=value,
            bg=CARD,
            fg=INK,
            font=ui_font(10, "bold"),
            wraplength=wraplength,
            justify="right",
            anchor="e",
        ).grid(row=row, column=1, sticky="e", padx=(28, 0), pady=3)
        parent.columnconfigure(1, weight=1)

    def close(self):
        self.grab_release()
        self.destroy()

    def exit_app(self):
        if not self.app.confirm_exit():
            self.grab_set()
            self.focus_set()
