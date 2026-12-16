import tkinter as tk

from backend import VendingError, cart_items, cart_total, finalize_purchase

from .keypad import Keypad
from .theme import (
    BG,
    CARD,
    DANGER,
    DISPLAY_BG,
    DISPLAY_MUTED,
    DISPLAY_TEXT,
    INK,
    LINE,
    MUTED,
    SUCCESS,
    mono_font,
    rupiah,
    ui_font,
)
from .widgets import (
    build_topbar,
    create_cash_chip,
    make_button,
    make_card,
    show_info,
)


class PaymentFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.items = cart_items(app.cart)
        self.total = cart_total(self.items)
        self.typed = ""

        topbar = build_topbar(
            self, "Pembayaran", lambda: self.app.show_purchase(keep_cart=True)
        )
        create_cash_chip(topbar).pack(side="right")

        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        main.columnconfigure(0, weight=3, uniform="payment")
        main.columnconfigure(1, weight=2, uniform="payment")
        main.rowconfigure(0, weight=1)

        summary_card = make_card(main)
        summary_card.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        summary_inner = tk.Frame(summary_card, bg=CARD)
        summary_inner.pack(fill="both", expand=True, padx=20, pady=18)

        tk.Label(
            summary_inner,
            text="Ringkasan Pesanan",
            bg=CARD,
            fg=INK,
            font=ui_font(13, "bold"),
        ).pack(anchor="w")

        list_frame = tk.Frame(summary_inner, bg=CARD)
        list_frame.pack(fill="both", expand=True, pady=(14, 10))
        for product, quantity in self.items:
            row = tk.Frame(list_frame, bg=CARD)
            row.pack(fill="x", pady=3)
            tk.Label(
                row,
                text=f"{quantity}x  {product['name']}",
                bg=CARD,
                fg=INK,
                font=ui_font(11),
            ).pack(side="left")
            tk.Label(
                row,
                text=rupiah(product["price"] * quantity),
                bg=CARD,
                fg=MUTED,
                font=ui_font(11, "bold"),
            ).pack(side="right")

        divider = tk.Frame(summary_inner, bg=LINE, height=1)
        divider.pack(fill="x", pady=6)

        total_row = tk.Frame(summary_inner, bg=CARD)
        total_row.pack(fill="x")
        tk.Label(
            total_row, text="Total tagihan", bg=CARD, fg=MUTED, font=ui_font(11)
        ).pack(side="left")
        tk.Label(
            total_row, text=rupiah(self.total), bg=CARD, fg=INK, font=ui_font(18, "bold")
        ).pack(side="right")

        tk.Label(
            summary_inner,
            text="Masukkan uang dengan nominal yang cukup. Kembalian diberikan otomatis.",
            bg=CARD,
            fg=MUTED,
            font=ui_font(9),
            wraplength=430,
            justify="left",
        ).pack(anchor="w", pady=(14, 0))

        panel = make_card(main)
        panel.grid(row=0, column=1, sticky="nsew")
        panel_inner = tk.Frame(panel, bg=CARD)
        panel_inner.pack(fill="both", expand=True, padx=18, pady=16)

        display = tk.Frame(panel_inner, bg=DISPLAY_BG)
        display.pack(fill="x")
        display_body = tk.Frame(display, bg=DISPLAY_BG)
        display_body.pack(fill="x", padx=18, pady=14)

        tk.Label(
            display_body,
            text="TOTAL TAGIHAN",
            bg=DISPLAY_BG,
            fg=DISPLAY_MUTED,
            font=ui_font(9, "bold"),
        ).pack(anchor="w")
        self.total_value = tk.Label(
            display_body,
            text=rupiah(self.total),
            bg=DISPLAY_BG,
            fg=DISPLAY_TEXT,
            font=mono_font(20, "bold"),
        )
        self.total_value.pack(anchor="w", pady=(2, 12))

        tk.Label(
            display_body,
            text="UANG DITERIMA",
            bg=DISPLAY_BG,
            fg=DISPLAY_MUTED,
            font=ui_font(9, "bold"),
        ).pack(anchor="w")
        self.paid_value = tk.Label(
            display_body,
            text="\u2013",
            bg=DISPLAY_BG,
            fg="#7dd3a7",
            font=mono_font(20, "bold"),
        )
        self.paid_value.pack(anchor="w", pady=(2, 0))

        quick = tk.Frame(panel_inner, bg=CARD)
        quick.pack(fill="x", pady=(12, 8))
        quick_options = [
            ("Uang pas", self.total),
            ("10.000", 10000),
            ("20.000", 20000),
            ("50.000", 50000),
            ("100.000", 100000),
        ]
        for index, (label, amount) in enumerate(quick_options):
            button = make_button(
                quick,
                label,
                lambda value=amount: self.set_amount(value),
                style="light",
                font=ui_font(9, "bold"),
            )
            button.configure(pady=5)
            button.grid(
                row=index // 3,
                column=index % 3,
                sticky="ew",
                padx=(0 if index % 3 == 0 else 4, 0),
                pady=3,
            )
        for column in range(3):
            quick.columnconfigure(column, weight=1)

        self.status_label = tk.Label(
            panel_inner,
            text="Masukkan nominal uang, lalu tekan #.",
            bg=CARD,
            fg=MUTED,
            font=ui_font(10),
            wraplength=330,
            justify="left",
            anchor="nw",
            height=2,
        )
        self.status_label.pack(fill="x", pady=(2, 10))

        keypad = Keypad(
            panel_inner, self.press_digit, self.press_clear, self.press_confirm
        )
        keypad.pack(fill="both", expand=True)

        make_button(panel_inner, "Bayar", self.process_payment, style="success").pack(
            fill="x", pady=(10, 0)
        )

    def press_digit(self, digit):
        if len(self.typed) >= 9:
            return
        self.typed += digit
        self.refresh_display()

    def press_clear(self):
        self.typed = ""
        self.refresh_display()

    def press_confirm(self):
        self.process_payment()

    def set_amount(self, amount):
        self.typed = str(amount)
        self.refresh_display()

    def refresh_display(self):
        self.paid_value.configure(
            text=rupiah(int(self.typed)) if self.typed else "\u2013"
        )

    def process_payment(self):
        if not self.items:
            show_info(
                self,
                "Pesanan Tidak Valid",
                "Produk pada keranjang tidak lagi tersedia. Silakan pilih ulang.",
            )
            self.app.show_purchase(keep_cart=True)
            return

        if not self.typed:
            self.set_status("Masukkan nominal uang terlebih dahulu.", "error")
            return

        try:
            order = finalize_purchase(self.app.cart, int(self.typed))
        except VendingError as error:
            self.handle_error(error)
            return

        self.app.cart = {}
        self.app.last_order = order
        self.app.show_finish()

    def handle_error(self, error):
        if error.code == "underpaid":
            self.set_status(
                f"Uang kurang {rupiah(error.data['missing'])}. Silakan tambah.", "error"
            )
            self.typed = ""
            self.refresh_display()
            return

        if error.code == "insufficient_cash":
            show_info(
                self,
                "Saldo Kas Tidak Cukup",
                "Mesin tidak memiliki cukup uang kembalian.\n\n"
                "Gunakan uang yang lebih kecil atau beli produk yang lebih banyak.",
            )
        elif error.code == "stock_changed":
            show_info(
                self,
                "Stok Berubah",
                f"Stok {error.data['name']} tidak lagi mencukupi. Silakan pilih ulang.",
            )
        else:
            show_info(
                self,
                "Pesanan Tidak Valid",
                "Produk pada keranjang tidak lagi tersedia. Silakan pilih ulang.",
            )
        self.app.show_purchase(keep_cart=True)

    def set_status(self, message, kind="info"):
        colors = {"info": MUTED, "success": SUCCESS, "error": DANGER}
        self.status_label.configure(text=message, fg=colors.get(kind, MUTED))
