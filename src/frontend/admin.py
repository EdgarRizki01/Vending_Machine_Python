import tkinter as tk

from backend import (
    VendingError,
    add_machine_cash,
    check_admin,
    create_product,
    delete_product,
    get_gross_profit,
    get_machine_cash,
    get_product_by_code,
    get_product_by_id,
    get_products,
    get_transactions,
    update_product,
    withdraw_machine_cash,
)

from .theme import (
    ACCENT,
    BG,
    CARD,
    DANGER,
    DISPLAY_BG,
    DISPLAY_MUTED,
    DISPLAY_TEXT,
    HISTORY_COLUMNS,
    INK,
    LINE,
    MUTED,
    PRODUCT_COLUMNS,
    SOFT,
    SUCCESS,
    rupiah,
    ui_font,
)
from .widgets import (
    ask_confirmation,
    build_table,
    fill_history_table,
    fill_product_table,
    make_button,
    make_card,
)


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
