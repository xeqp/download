import tkinter as tk
from photo_upload_app.ui.main_window import MainWindow

def main():
    """Точка входа в приложение"""
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()