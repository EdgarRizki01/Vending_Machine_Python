import tkinter as tk

from .admin import AdminLoginDialog, AdminWindow
from .invoice import InvoiceDialog
from .payment import PaymentFrame
from .purchase import PurchaseFrame
from .theme import APP_NAME, BG, pick_fonts
from .widgets import ask_confirmation, setup_styles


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
