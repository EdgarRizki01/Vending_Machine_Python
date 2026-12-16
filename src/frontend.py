import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

from admin_backend import (
    add_machine_cash,
    check_admin,
    create_product,
    delete_product,
    get_gross_profit,
    get_transactions,
    update_product,
    withdraw_machine_cash,
)
from backend import (
    VendingError,
    add_to_cart,
    cart_items,
    cart_total,
    finalize_purchase,
    get_machine_cash,
    get_product_by_code,
    get_product_by_id,
    get_products,
)

APP_NAME = "Vending Machine"

BG = "#eef1f6"
CARD = "#ffffff"
INK = "#16202f"
MUTED = "#6c7a90"
LINE = "#dce3ee"
SOFT = "#f4f6fa"
ACCENT = "#2f6bff"
ACCENT_DARK = "#1f52cc"
SUCCESS = "#0e9f6e"
DANGER = "#d64545"
DANGER_DARK = "#b83333"
DISPLAY_BG = "#131c2d"
DISPLAY_TEXT = "#f2f6ff"
DISPLAY_MUTED = "#8296b8"
KEY_BG = "#2c3a52"
KEY_HOVER = "#3d4f6d"

FONT_FAMILY = "DejaVu Sans"
MONO_FAMILY = "DejaVu Sans Mono"

PRODUCT_COLUMNS = (
    ("code", "KODE", 80, "center"),
    ("name", "PRODUK", 250, "w"),
    ("price", "HARGA", 110, "e"),
    ("stock", "STOK", 70, "center"),
)

HISTORY_COLUMNS = (
    ("time", "WAKTU", 120, "w"),
    ("items", "PRODUK", 240, "w"),
    ("total", "TOTAL", 100, "e"),
    ("paid", "BAYAR", 100, "e"),
    ("change", "KEMBALIAN", 110, "e"),
)


def ui_font(size=11, weight="normal"):
    return (FONT_FAMILY, size, weight)


def mono_font(size=14, weight="normal"):
    return (MONO_FAMILY, size, weight)


def rupiah(amount):
    return "Rp " + f"{int(amount):,}".replace(",", ".")


def pick_fonts(root):
    global FONT_FAMILY, MONO_FAMILY
    families = set(tkfont.families(root))
    for name in ("Segoe UI", "Open Sans", "DejaVu Sans", "Arial"):
        if name in families:
            FONT_FAMILY = name
            break
    for name in ("Consolas", "JetBrains Mono", "DejaVu Sans Mono", "Courier New"):
        if name in families:
            MONO_FAMILY = name
            break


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


class PurchaseFrame(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg=BG)
        self.app = app
        self.mode = "code"
        self.typed = ""
        self.selected_product = None

        topbar = build_topbar(self, "Vending Machine")
        make_button(topbar, "Keluar", self.app.confirm_exit, style="danger").pack(
            side="right", padx=(0, 10)
        )
        make_button(topbar, "Admin", self.app.show_admin_login, style="light").pack(
            side="right", padx=(0, 8)
        )

        main = tk.Frame(self, bg=BG)
        main.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        main.columnconfigure(0, weight=3, uniform="purchase")
        main.columnconfigure(1, weight=2, uniform="purchase")
        main.rowconfigure(0, weight=1)

        left = tk.Frame(main, bg=BG)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        left.rowconfigure(0, weight=1)

        products_card = make_card(left)
        products_card.grid(row=0, column=0, sticky="nsew")
        products_inner = tk.Frame(products_card, bg=CARD)
        products_inner.pack(fill="both", expand=True, padx=18, pady=16)

        heading = tk.Frame(products_inner, bg=CARD)
        heading.pack(fill="x", pady=(0, 10))
        tk.Label(
            heading, text="Daftar Produk", bg=CARD, fg=INK, font=ui_font(13, "bold")
        ).pack(side="left")
        tk.Label(
            heading,
            text="Klik produk atau ketik kodenya",
            bg=CARD,
            fg=MUTED,
            font=ui_font(9),
        ).pack(side="right")

        table_container, self.product_table = build_table(
            products_inner, PRODUCT_COLUMNS, height=8
        )
        table_container.pack(fill="both", expand=True)
        fill_product_table(self.product_table, get_products())
        self.product_table.bind("<ButtonRelease-1>", self.on_table_click)

        cart_card = make_card(left)
        cart_card.grid(row=1, column=0, sticky="ew", pady=(16, 0))
        cart_inner = tk.Frame(cart_card, bg=CARD)
        cart_inner.pack(fill="x", padx=18, pady=14)

        cart_heading = tk.Frame(cart_inner, bg=CARD)
        cart_heading.pack(fill="x")
        tk.Label(
            cart_heading, text="Keranjang", bg=CARD, fg=INK, font=ui_font(13, "bold")
        ).pack(side="left")
        clear_button = make_button(
            cart_heading, "Kosongkan", self.clear_cart, style="light", font=ui_font(9, "bold")
        )
        clear_button.configure(pady=4)
        clear_button.pack(side="right")

        self.cart_items = tk.Frame(cart_inner, bg=CARD)
        self.cart_items.pack(fill="x", pady=(10, 6))

        footer = tk.Frame(cart_inner, bg=CARD)
        footer.pack(fill="x")
        tk.Label(footer, text="Total", bg=CARD, fg=MUTED, font=ui_font(10)).pack(
            side="left"
        )
        self.total_label = tk.Label(
            footer, text=rupiah(0), bg=CARD, fg=INK, font=ui_font(14, "bold")
        )
        self.total_label.pack(side="left", padx=(8, 0))
        make_button(footer, "Bayar Sekarang", self.open_payment, style="primary").pack(
            side="right"
        )

        panel = make_card(main)
        panel.grid(row=0, column=1, sticky="nsew")
        panel_inner = tk.Frame(panel, bg=CARD)
        panel_inner.pack(fill="both", expand=True, padx=18, pady=16)

        display = tk.Frame(panel_inner, bg=DISPLAY_BG)
        display.pack(fill="x")
        display_body = tk.Frame(display, bg=DISPLAY_BG)
        display_body.pack(fill="x", padx=18, pady=16)
        self.prompt_label = tk.Label(
            display_body,
            text="KODE PRODUK",
            bg=DISPLAY_BG,
            fg=DISPLAY_MUTED,
            font=ui_font(9, "bold"),
        )
        self.prompt_label.pack(anchor="w")
        self.value_label = tk.Label(
            display_body,
            text="\u2013",
            bg=DISPLAY_BG,
            fg=DISPLAY_TEXT,
            font=mono_font(24, "bold"),
        )
        self.value_label.pack(anchor="w", pady=(6, 4))
        self.hint_label = tk.Label(
            display_body,
            text="Ketik kode lalu tekan #",
            bg=DISPLAY_BG,
            fg=DISPLAY_MUTED,
            font=ui_font(9),
        )
        self.hint_label.pack(anchor="w")

        self.status_label = tk.Label(
            panel_inner,
            text="",
            bg=CARD,
            fg=MUTED,
            font=ui_font(10),
            wraplength=330,
            justify="left",
            anchor="nw",
            height=2,
        )
        self.status_label.pack(fill="x", pady=(12, 10))

        keypad = Keypad(
            panel_inner, self.press_digit, self.press_clear, self.press_confirm
        )
        keypad.pack(fill="both", expand=True)

        tk.Label(
            panel_inner,
            text="* hapus   \u00b7   # konfirmasi",
            bg=CARD,
            fg=MUTED,
            font=ui_font(9),
        ).pack(anchor="center", pady=(8, 0))

        self.refresh_cart()
        self.refresh_display()
        self.set_status("Masukkan kode produk untuk memulai.", "info")

    def press_digit(self, digit):
        limit = 2 if self.mode in ("code", "qty") else 9
        if len(self.typed) >= limit:
            return
        self.typed += digit
        self.refresh_display()

    def press_clear(self):
        self.typed = ""
        self.refresh_display()

    def press_confirm(self):
        if self.mode == "code":
            self.submit_code()
        else:
            self.submit_quantity()

    def submit_code(self):
        if not self.typed:
            self.set_status("Masukkan kode produk terlebih dahulu.", "error")
            return
        product = get_product_by_code(self.typed)
        self.typed = ""
        if product is None:
            self.set_status("Kode produk tidak ditemukan.", "error")
            self.refresh_display()
            return
        self.selected_product = product
        self.mode = "qty"
        self.set_status(f"{product['name']} dipilih. Masukkan jumlah.", "info")
        self.refresh_display()

    def submit_quantity(self):
        if self.selected_product is None:
            return
        if not self.typed:
            self.set_status("Masukkan jumlah terlebih dahulu.", "error")
            return

        quantity = int(self.typed)
        product = self.selected_product
        self.typed = ""

        try:
            add_to_cart(self.app.cart, product, quantity)
        except VendingError as error:
            if error.code == "invalid_quantity":
                self.set_status("Jumlah minimal 1.", "error")
            else:
                self.set_status(
                    f"Stok tidak cukup. Tersisa {error.data['available']} pcs.", "error"
                )
        else:
            self.mode = "code"
            self.selected_product = None
            self.set_status(
                f"{quantity}x {product['name']} ditambahkan ke keranjang.", "success"
            )
            self.refresh_cart()

        self.refresh_display()

    def on_table_click(self, event):
        row = self.product_table.identify_row(event.y)
        if not row:
            return
        product = get_product_by_id(int(row))
        if product is None:
            return
        self.product_table.selection_set(row)
        self.selected_product = product
        self.mode = "qty"
        self.typed = ""
        self.set_status(f"{product['name']} dipilih. Masukkan jumlah.", "info")
        self.refresh_display()

    def refresh_display(self):
        if self.mode == "code" or self.selected_product is None:
            self.prompt_label.configure(text="KODE PRODUK")
            self.hint_label.configure(text="Ketik kode lalu tekan #")
        else:
            self.prompt_label.configure(
                text=f"JUMLAH \u00b7 {self.selected_product['name'].upper()}"
            )
            self.hint_label.configure(text="Ketik jumlah lalu tekan #")
        self.value_label.configure(text=self.typed if self.typed else "\u2013")

    def refresh_cart(self):
        for child in self.cart_items.winfo_children():
            child.destroy()

        items = cart_items(self.app.cart)
        if not items:
            tk.Label(
                self.cart_items,
                text="Keranjang masih kosong. Pilih produk terlebih dahulu.",
                bg=CARD,
                fg=MUTED,
                font=ui_font(9),
            ).pack(anchor="w")
        else:
            for product, quantity in items:
                subtotal = product["price"] * quantity
                row = tk.Frame(self.cart_items, bg=CARD)
                row.pack(fill="x", pady=2)
                tk.Label(
                    row,
                    text=f"{quantity}x  {product['name']}",
                    bg=CARD,
                    fg=INK,
                    font=ui_font(10),
                ).pack(side="left")
                tk.Label(
                    row,
                    text=rupiah(subtotal),
                    bg=CARD,
                    fg=MUTED,
                    font=ui_font(10, "bold"),
                ).pack(side="right")

        self.total_label.configure(text=rupiah(cart_total(items)))

    def clear_cart(self):
        self.app.cart = {}
        self.refresh_cart()
        self.set_status("Keranjang dikosongkan.", "info")

    def open_payment(self):
        if not self.app.cart:
            self.set_status("Keranjang masih kosong.", "error")
            return
        self.app.show_payment()

    def set_status(self, message, kind="info"):
        colors = {"info": MUTED, "success": SUCCESS, "error": DANGER}
        self.status_label.configure(text=message, fg=colors.get(kind, MUTED))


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


class AdminLoginDialog(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.title("Login Admin")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(app)

        card = make_card(self)
        card.pack(fill="both", expand=True, padx=1, pady=1)

        header = tk.Frame(card, bg=DISPLAY_BG)
        header.pack(fill="x")
        tk.Label(
            header,
            text="ADMIN ACCESS",
            bg=DISPLAY_BG,
            fg=DISPLAY_TEXT,
            font=ui_font(15, "bold"),
        ).pack(anchor="w", padx=26, pady=(20, 4))
        tk.Label(
            header,
            text="Masukkan akun admin untuk mengelola mesin.",
            bg=DISPLAY_BG,
            fg=DISPLAY_MUTED,
            font=ui_font(9),
        ).pack(anchor="w", padx=26, pady=(0, 18))

        body = tk.Frame(card, bg=CARD)
        body.pack(fill="both", expand=True, padx=26, pady=20)

        tk.Label(
            body, text="USERNAME", bg=CARD, fg=MUTED, font=ui_font(8, "bold")
        ).pack(anchor="w")
        self.username_entry = self.add_entry(body)
        self.username_entry.focus_set()

        tk.Label(
            body, text="PASSWORD", bg=CARD, fg=MUTED, font=ui_font(8, "bold")
        ).pack(anchor="w", pady=(14, 0))
        self.password_entry = self.add_entry(body, show="\u2022")

        self.error_label = tk.Label(
            body, text="", bg=CARD, fg=DANGER, font=ui_font(9), anchor="w"
        )
        self.error_label.pack(fill="x", pady=(12, 0))

        make_button(body, "Masuk", self.submit, style="primary").pack(
            fill="x", pady=(10, 0)
        )

        self.username_entry.bind("<Return>", lambda event: self.submit())
        self.password_entry.bind("<Return>", lambda event: self.submit())
        self.protocol("WM_DELETE_WINDOW", self.destroy)

        self.update_idletasks()
        width = 420
        height = self.winfo_reqheight()
        x = app.winfo_rootx() + (app.winfo_width() - width) // 2
        y = app.winfo_rooty() + (app.winfo_height() - height) // 3
        self.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")
        self.grab_set()

    def add_entry(self, parent, show=None):
        entry = tk.Entry(
            parent,
            font=ui_font(11),
            bg=SOFT,
            fg=INK,
            relief="flat",
            highlightthickness=1,
            highlightbackground=LINE,
            highlightcolor=ACCENT,
            insertbackground=INK,
            show=show or "",
        )
        entry.pack(fill="x", ipady=7, pady=(4, 0))
        return entry

    def submit(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        if not username or not password:
            self.error_label.configure(text="Username dan password wajib diisi.")
            return
        if check_admin(username, password):
            self.app.admin_username = username
            self.grab_release()
            self.destroy()
            self.app.show_admin()
        else:
            self.error_label.configure(text="Login gagal. Periksa username dan password.")
            self.password_entry.delete(0, "end")
            self.password_entry.focus_set()


class AdminWindow(tk.Toplevel):
    OPERATIONS = (
        ("create", "Tambah Produk"),
        ("update", "Ubah Produk"),
        ("delete", "Hapus Produk"),
        ("read", "Riwayat & Saldo"),
        ("cash", "Uang Sisa"),
    )

    TITLES = {
        "create": ("Tambah Produk", "Isi data produk baru untuk mesin."),
        "update": ("Ubah Produk", "Pilih produk pada tabel, ubah datanya, lalu simpan."),
        "delete": ("Hapus Produk", "Pilih produk yang ingin dihapus dari mesin."),
        "read": ("Riwayat & Saldo", "Histori transaksi di database dan saldo kas terkini."),
        "cash": ("Uang Sisa", "Saldo kembalian mesin, tambah uang, dan tarik tunai."),
    }

    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.title("Panel Admin")
        self.configure(bg=LINE)
        self.minsize(980, 700)
        self.transient(app)
        self.protocol("WM_DELETE_WINDOW", self.logout)
        self.current_operation = "create"
        self.feedback_after = None

        shell = tk.Frame(self, bg=BG)
        shell.pack(fill="both", expand=True, padx=1, pady=1)

        header = tk.Frame(shell, bg=DISPLAY_BG)
        header.pack(fill="x")
        tk.Label(
            header,
            text="PANEL ADMIN",
            bg=DISPLAY_BG,
            fg=DISPLAY_TEXT,
            font=ui_font(16, "bold"),
        ).pack(side="left", padx=24, pady=16)
        tk.Label(
            header,
            text=f"Masuk sebagai {self.app.admin_username}",
            bg=DISPLAY_BG,
            fg=DISPLAY_MUTED,
            font=ui_font(9),
        ).pack(side="left", padx=(10, 0))
        make_button(header, "Logout", self.logout, style="danger").pack(
            side="right", padx=24, pady=12
        )

        main = tk.Frame(shell, bg=BG)
        main.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        main.columnconfigure(0, minsize=210)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        sidebar = make_card(main)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        sidebar_inner = tk.Frame(sidebar, bg=CARD)
        sidebar_inner.pack(fill="both", expand=True, padx=14, pady=16)

        tk.Label(
            sidebar_inner,
            text="MENU ADMIN",
            bg=CARD,
            fg=MUTED,
            font=ui_font(8, "bold"),
        ).pack(anchor="w", pady=(0, 10))
        for key, label in self.OPERATIONS:
            make_button(
                sidebar_inner,
                label,
                lambda operation=key: self.open_operation(operation),
                style="light",
                font=ui_font(10, "bold"),
                anchor="w",
            ).pack(fill="x", pady=3)

        content_card = make_card(main)
        content_card.grid(row=0, column=1, sticky="nsew")
        content_inner = tk.Frame(content_card, bg=CARD)
        content_inner.pack(fill="both", expand=True, padx=24, pady=22)

        self.title_label = tk.Label(
            content_inner, text="", bg=CARD, fg=INK, font=ui_font(18, "bold")
        )
        self.title_label.pack(anchor="w")
        self.subtitle_label = tk.Label(
            content_inner, text="", bg=CARD, fg=MUTED, font=ui_font(10)
        )
        self.subtitle_label.pack(anchor="w", pady=(3, 0))

        self.feedback = tk.Label(
            content_inner,
            text="",
            bg=CARD,
            fg=MUTED,
            font=ui_font(9, "bold"),
            anchor="w",
            justify="left",
            wraplength=620,
        )
        self.feedback.pack(side="bottom", fill="x", pady=(10, 0))

        self.content_body = tk.Frame(content_inner, bg=CARD)
        self.content_body.pack(fill="both", expand=True, pady=(18, 0))

        self.open_operation("create")

        self.update_idletasks()
        width, height = 1040, 740
        x = app.winfo_rootx() + (app.winfo_width() - width) // 2
        y = app.winfo_rooty() + (app.winfo_height() - height) // 3
        self.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")
        self.grab_set()

    def open_operation(self, key):
        self.current_operation = key
        title, subtitle = self.TITLES[key]
        self.title_label.configure(text=title)
        self.subtitle_label.configure(text=subtitle)
        self.set_feedback("")
        for child in self.content_body.winfo_children():
            child.destroy()

        builders = {
            "create": self.build_create,
            "update": self.build_update,
            "delete": self.build_delete,
            "read": self.build_read,
            "cash": self.build_cash,
        }
        builders[key]()

    def set_feedback(self, text, fg=MUTED, clear_after=None):
        if self.feedback_after is not None:
            self.after_cancel(self.feedback_after)
            self.feedback_after = None
        if not self.winfo_exists():
            return
        self.feedback.configure(text=text, fg=fg)
        if clear_after:
            self.feedback_after = self.after(
                clear_after, lambda: self.clear_feedback(text)
            )

    def clear_feedback(self, expected=None):
        self.feedback_after = None
        if not self.winfo_exists():
            return
        if expected is None or self.feedback.cget("text") == expected:
            self.feedback.configure(text="")

    def after_success(self, message):
        self.open_operation(self.current_operation)
        self.set_feedback(message, SUCCESS, clear_after=5000)

    def add_field(self, parent, row, column, label, variable):
        tk.Label(
            parent, text=label, bg=CARD, fg=MUTED, font=ui_font(8, "bold")
        ).grid(row=row, column=column, sticky="w", pady=(0, 4))
        entry = tk.Entry(
            parent,
            textvariable=variable,
            font=ui_font(11),
            bg=SOFT,
            fg=INK,
            relief="flat",
            highlightthickness=1,
            highlightbackground=LINE,
            highlightcolor=ACCENT,
            insertbackground=INK,
        )
        entry.grid(
            row=row + 1,
            column=column,
            sticky="ew",
            ipady=7,
            padx=(0, 12) if column == 0 else (0, 0),
            pady=(0, 12),
        )
        return entry

    def create_form(self, parent):
        self.code_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.price_var = tk.StringVar()
        self.stock_var = tk.StringVar()

        form = tk.Frame(parent, bg=CARD)
        form.pack(fill="x")
        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)
        self.add_field(form, 0, 0, "KODE PRODUK", self.code_var)
        self.add_field(form, 0, 1, "NAMA PRODUK", self.name_var)
        self.add_field(form, 2, 0, "HARGA (RP)", self.price_var)
        self.add_field(form, 2, 1, "STOK", self.stock_var)
        return form

    def read_form(self):
        code = self.code_var.get().strip()
        name = self.name_var.get().strip()
        price_text = self.price_var.get().strip()
        stock_text = self.stock_var.get().strip()
        if not code or not name or not price_text or not stock_text:
            return None, "Semua kolom wajib diisi."
        if not price_text.isdigit() or not stock_text.isdigit():
            return None, "Harga dan stok harus berupa angka."
        return (code, name, int(price_text), int(stock_text)), None

    def build_create(self):
        form = self.create_form(self.content_body)
        tk.Label(
            form,
            text="Kode produk harus unik, misalnya 07.",
            bg=CARD,
            fg=MUTED,
            font=ui_font(9),
        ).grid(row=4, column=0, sticky="w", pady=(0, 14))
        make_button(form, "Simpan Produk", self.save_create, style="primary").grid(
            row=5, column=0, sticky="w"
        )

        tip = tk.Frame(self.content_body, bg=SOFT)
        tip.pack(fill="x", pady=(24, 0))
        tk.Label(
            tip,
            text="TIPS",
            bg=SOFT,
            fg=MUTED,
            font=ui_font(8, "bold"),
        ).pack(anchor="w", padx=16, pady=(12, 2))
        tk.Label(
            tip,
            text="Produk yang ditambahkan langsung muncul di daftar produk mesin. "
            "Gunakan kode 1-2 digit agar mudah diketik lewat keypad.",
            bg=SOFT,
            fg=MUTED,
            font=ui_font(9),
            wraplength=560,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(0, 12))

    def save_create(self):
        values, error = self.read_form()
        if error:
            self.set_feedback(error, DANGER)
            return
        code, name, price, stock = values
        if get_product_by_code(code):
            self.set_feedback("Kode produk sudah digunakan.", DANGER)
            return
        if not ask_confirmation(
            self, "Konfirmasi", "Apakah kamu akan menambahkan produk ini?"
        ):
            self.set_feedback("Penambahan produk dibatalkan.")
            return
        create_product(code, name, price, stock)
        self.after_success(f"Produk '{name}' berhasil ditambahkan.")

    def build_update(self):
        container, table = build_table(self.content_body, PRODUCT_COLUMNS, height=6)
        container.pack(fill="x")
        fill_product_table(table, get_products())
        self.editing_id = None

        form = self.create_form(self.content_body)
        form.pack(fill="x", pady=(16, 0))

        def select_product(event):
            row = table.identify_row(event.y)
            if not row:
                return
            product = get_product_by_id(int(row))
            if product is None:
                return
            table.selection_set(row)
            self.editing_id = product["id"]
            self.code_var.set(product["code"])
            self.name_var.set(product["name"])
            self.price_var.set(product["price"])
            self.stock_var.set(product["stock"])
            self.set_feedback(f"Mengubah: {product['name']}")

        table.bind("<ButtonRelease-1>", select_product)

        make_button(
            self.content_body, "Simpan Perubahan", self.save_update, style="primary"
        ).pack(anchor="w", pady=(4, 0))

    def save_update(self):
        if self.editing_id is None:
            self.set_feedback("Pilih produk pada tabel terlebih dahulu.", DANGER)
            return
        values, error = self.read_form()
        if error:
            self.set_feedback(error, DANGER)
            return
        code, name, price, stock = values
        duplicate = get_product_by_code(code)
        if duplicate and duplicate["id"] != self.editing_id:
            self.set_feedback("Kode produk sudah digunakan.", DANGER)
            return
        if not ask_confirmation(
            self, "Konfirmasi", "Apakah kamu akan mengubah produk ini?"
        ):
            self.set_feedback("Perubahan produk dibatalkan.")
            return
        update_product(self.editing_id, code, name, price, stock)
        self.after_success(f"Produk '{name}' berhasil diperbarui.")

    def build_delete(self):
        container, table = build_table(self.content_body, PRODUCT_COLUMNS, height=9)
        container.pack(fill="x")
        fill_product_table(table, get_products())

        def delete_selected():
            selection = table.selection()
            if not selection:
                self.set_feedback("Pilih produk pada tabel terlebih dahulu.", DANGER)
                return
            product = get_product_by_id(int(selection[0]))
            if product is None:
                return
            if ask_confirmation(
                self, "Konfirmasi", "Apakah kamu akan menghapus produk ini?"
            ):
                delete_product(product["id"])
                self.after_success(f"Produk '{product['name']}' berhasil dihapus.")
            else:
                self.set_feedback("Penghapusan produk dibatalkan.")

        make_button(
            self.content_body, "Hapus Produk Terpilih", delete_selected, style="danger_solid"
        ).pack(anchor="w", pady=(16, 0))

    def build_read(self):
        stats = (
            (
                "SALDO KAS MESIN SAAT INI",
                rupiah(get_machine_cash()),
                "Saldo untuk kembalian pembeli.",
            ),
            (
                "TOTAL KEUNTUNGAN KOTOR",
                rupiah(get_gross_profit()),
                "Jumlah seluruh total transaksi.",
            ),
        )
        summary = tk.Frame(self.content_body, bg=CARD)
        summary.pack(fill="x", pady=(0, 16))
        for index, (label, value, note) in enumerate(stats):
            summary.columnconfigure(index, weight=1)
            box = tk.Frame(summary, bg=SOFT)
            box.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=(0 if index == 0 else 8, 0),
            )
            tk.Label(
                box,
                text=label,
                bg=SOFT,
                fg=MUTED,
                font=ui_font(8, "bold"),
            ).pack(anchor="w", padx=16, pady=(12, 0))
            tk.Label(
                box,
                text=value,
                bg=SOFT,
                fg=INK,
                font=ui_font(19, "bold"),
            ).pack(anchor="w", padx=16, pady=(0, 2))
            tk.Label(
                box,
                text=note,
                bg=SOFT,
                fg=MUTED,
                font=ui_font(8),
            ).pack(anchor="w", padx=16, pady=(0, 12))

        transactions = get_transactions()
        container, table = build_table(self.content_body, HISTORY_COLUMNS, height=8)
        container.pack(fill="both", expand=True)
        fill_history_table(table, transactions)

        footer = tk.Frame(self.content_body, bg=CARD)
        footer.pack(fill="x", pady=(12, 0))
        tk.Label(
            footer,
            text=f"{len(transactions)} transaksi tercatat",
            bg=CARD,
            fg=MUTED,
            font=ui_font(9, "bold"),
        ).pack(anchor="w")

    def build_cash(self):
        box = tk.Frame(self.content_body, bg=SOFT)
        box.pack(fill="x", pady=(0, 18))
        tk.Label(
            box,
            text="UANG KEMBALIAN TERSEDIA",
            bg=SOFT,
            fg=MUTED,
            font=ui_font(9, "bold"),
        ).pack(anchor="w", padx=24, pady=(18, 0))
        self.cash_balance_label = tk.Label(
            box,
            text=rupiah(get_machine_cash()),
            bg=SOFT,
            fg=INK,
            font=ui_font(30, "bold"),
        )
        self.cash_balance_label.pack(anchor="w", padx=24, pady=(2, 2))
        tk.Label(
            box,
            text="Saldo ini dipakai untuk memberikan kembalian kepada pembeli.",
            bg=SOFT,
            fg=MUTED,
            font=ui_font(9),
        ).pack(anchor="w", padx=24, pady=(0, 18))

        self.cash_form(
            "TAMBAH UANG SISA (RP)", "Tambah Uang", "primary", "cash_var", self.save_add_cash
        ).focus_set()
        self.cash_form(
            "TARIK TUNAI (RP)", "Tarik Tunai", "danger_solid", "withdraw_var", self.save_withdraw
        )

    def cash_form(self, label, action_text, style, variable_name, command):
        form = tk.Frame(self.content_body, bg=CARD)
        form.pack(fill="x", pady=(0, 14))
        tk.Label(
            form,
            text=label,
            bg=CARD,
            fg=MUTED,
            font=ui_font(8, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        variable = tk.StringVar()
        setattr(self, variable_name, variable)

        entry = tk.Entry(
            form,
            textvariable=variable,
            font=ui_font(11),
            bg=SOFT,
            fg=INK,
            relief="flat",
            highlightthickness=1,
            highlightbackground=LINE,
            highlightcolor=ACCENT,
            insertbackground=INK,
        )
        entry.pack(fill="x", ipady=7, pady=(0, 8))

        quick = tk.Frame(form, bg=CARD)
        quick.pack(fill="x", pady=(0, 10))
        for index, amount in enumerate((10000, 20000, 50000, 100000)):
            button = make_button(
                quick,
                rupiah(amount),
                lambda value=amount: variable.set(str(value)),
                style="light",
                font=ui_font(9, "bold"),
            )
            button.configure(pady=5)
            button.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=(0 if index == 0 else 4, 0),
            )
        for column in range(4):
            quick.columnconfigure(column, weight=1)

        make_button(form, action_text, command, style=style).pack(anchor="w")
        return entry

    def save_add_cash(self):
        text = self.cash_var.get().strip()
        if not text.isdigit() or int(text) < 1:
            self.set_feedback("Masukkan nominal uang yang valid.", DANGER)
            return
        amount = int(text)
        add_machine_cash(amount)
        self.cash_var.set("")
        self.refresh_cash_balance()
        self.set_feedback(
            f"Uang sisa {rupiah(amount)} berhasil ditambahkan.",
            SUCCESS,
            clear_after=5000,
        )

    def save_withdraw(self):
        text = self.withdraw_var.get().strip()
        if not text.isdigit() or int(text) < 1:
            self.set_feedback("Masukkan nominal penarikan yang valid.", DANGER)
            return
        amount = int(text)
        try:
            withdraw_machine_cash(amount)
        except VendingError as error:
            self.set_feedback(
                f"Saldo tidak cukup. Tersedia {rupiah(error.data['cash'])}.", DANGER
            )
            return
        self.withdraw_var.set("")
        self.refresh_cash_balance()
        self.set_feedback(
            f"Tarik tunai {rupiah(amount)} berhasil.", SUCCESS, clear_after=5000
        )

    def refresh_cash_balance(self):
        self.cash_balance_label.configure(text=rupiah(get_machine_cash()))

    def logout(self):
        if not ask_confirmation(
            self, "Konfirmasi", "Apakah kamu benar-benar akan logout?"
        ):
            self.grab_set()
            return
        if self.feedback_after is not None:
            self.after_cancel(self.feedback_after)
            self.feedback_after = None
        self.grab_release()
        self.destroy()
        self.app.show_purchase()


class VendingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.configure(bg=BG)
        self.minsize(980, 740)

        pick_fonts(self)
        setup_styles(self)

        self.cart = {}
        self.last_order = None
        self.admin_username = None

        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True)

        self.current_frame = None
        self.show_purchase()

        self.update_idletasks()
        width, height = 1080, 800
        x = (self.winfo_screenwidth() - width) // 2
        y = (self.winfo_screenheight() - height) // 3
        self.geometry(f"{width}x{height}+{max(x, 0)}+{max(y, 0)}")

    def switch_to(self, frame_class):
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = frame_class(self.container, self)
        self.current_frame.pack(fill="both", expand=True)

    def confirm_exit(self):
        if ask_confirmation(
            self, "Keluar", "Apakah Anda yakin ingin keluar dari program?"
        ):
            self.destroy()
            return True
        return False

    def show_purchase(self, keep_cart=False):
        if not keep_cart:
            self.cart = {}
        self.switch_to(PurchaseFrame)

    def show_payment(self):
        if not self.cart:
            self.show_purchase()
            return
        self.switch_to(PaymentFrame)

    def show_finish(self):
        self.show_purchase()
        InvoiceDialog(self)

    def show_admin_login(self):
        for child in self.winfo_children():
            if isinstance(child, AdminLoginDialog):
                return
        AdminLoginDialog(self)

    def show_admin(self):
        AdminWindow(self)

