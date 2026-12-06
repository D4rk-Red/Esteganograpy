import customtkinter as ctk

from config import (
    APPEARANCE_MODE,
    COLOR_THEME,
    WINDOW_MIN_SIZE,
    WINDOW_SIZE,
    WINDOW_TITLE,
)
from core.service import SteganoService
from gui.main_view import MainView


class App(ctk.CTk):
    def __init__(self):
        ctk.set_appearance_mode(APPEARANCE_MODE)
        ctk.set_default_color_theme(COLOR_THEME)
        super().__init__()

        self.title(WINDOW_TITLE)
        self.geometry(WINDOW_SIZE)
        self.minsize(*WINDOW_MIN_SIZE)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._view = MainView(self, SteganoService())
        self._view.grid(row=0, column=0, padx=16, pady=16, sticky="nsew")