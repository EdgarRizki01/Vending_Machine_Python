from backend import siapkan_database
from ui import VendingApp


def main():
    siapkan_database()
    app = VendingApp()
    app.mainloop()


if __name__ == "__main__":
    main()
