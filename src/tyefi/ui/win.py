from tkinter import *
from tkinter import ttk

from ttkthemes import ThemedTk


class TyefiUI:
    def __init__(self):
        self.__root = ThemedTk(theme="equilux")
        self.__is_running = False
        
    def run(self):
        self.__is_running = True
        self.__root.mainloop()