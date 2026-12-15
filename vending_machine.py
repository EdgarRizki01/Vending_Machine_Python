from backend import init_database
from frontend import VendingApp


def main():
    init_database()
    app = VendingApp()
    app.mainloop()


if __name__ == "__main__":
    main()
