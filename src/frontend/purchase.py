import tkinter as tk

from backend import (
    VendingError,
    add_to_cart,
    cart_items,
    cart_total,
    get_product_by_code,
    get_product_by_id,
    get_products,
)

from .keypad import Keypad
from .theme import (
    BG,
    CARD,
    DANGER,
    DISPLAY_BG,
    DISPLAY_MUTED,
    DISPLAY_TEXT,
    INK,
    MUTED,
    PRODUCT_COLUMNS,
    SUCCESS,
    mono_font,
    rupiah,
    ui_font,
)
from .widgets import (
    build_table,
    build_topbar,
    fill_product_table,
    make_button,
    make_card,
)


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
