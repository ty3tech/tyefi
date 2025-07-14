from tyefi.__init__ import *
from tkinter import *
from tkinter import ttk


class HomePage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.create_widgets()

    def create_widgets(self):
        self.label = ttk.Label(self, text="Welcome to the Home Page")
        self.label.pack(pady=10)

        self.button = ttk.Button(self, text="Go to Settings",
                                 command=lambda: self.controller.show_frame("SettingsPage"))
        self.button.pack(pady=5)

        self.quit_button = ttk.Button(self, text="Quit", command=self.quit)
        self.quit_button.pack(pady=5)