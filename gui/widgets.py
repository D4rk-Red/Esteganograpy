from pathlib import Path
from tkinter import filedialog
from typing import Callable

import customtkinter as ctk

from config import ALLOWED_EXTENSIONS, MAX_TEXT_LENGTH

STATUS_COLORS = {
    "info": ("gray20", "gray80"),
    "ok": ("#1a7f37", "#3fb950"),
    "error": ("#cf222e", "#ff7b72"),
}


class FileSelector(ctk.CTkFrame):
    def __init__(self, master, on_change: Callable[[Path], None]):
        super().__init__(master)
        self._on_change = on_change
        self._path: Path | None = None
        self.grid_columnconfigure(0, weight=1)

        self._label = ctk.CTkLabel(
            self, text="Ningun archivo seleccionado", anchor="w"
        )
        self._label.grid(row=0, column=0, padx=12, pady=12, sticky="ew")

        self._button = ctk.CTkButton(
            self, text="Seleccionar archivo", command=self._browse
        )
        self._button.grid(row=0, column=1, padx=12, pady=12)

    @property
    def path(self) -> Path | None:
        return self._path

    def set_enabled(self, enabled: bool) -> None:
        self._button.configure(state="normal" if enabled else "disabled")

    def _browse(self) -> None:
        patterns = tuple(f"*{ext}" for ext in sorted(ALLOWED_EXTENSIONS))
        selected = filedialog.askopenfilename(
            title="Seleccionar archivo",
            filetypes=[("Archivos soportados", patterns), ("Todos", "*.*")],
        )
        if not selected:
            return
        self._path = Path(selected)
        self._label.configure(text=self._path.name)
        self._on_change(self._path)


class PasswordField(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self, text="Contrasena").grid(
            row=0, column=0, padx=(0, 12), sticky="w"
        )
        self._entry = ctk.CTkEntry(self, show="*")
        self._entry.grid(row=0, column=1, sticky="ew")

        self._visible = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            self,
            text="Mostrar",
            variable=self._visible,
            command=self._toggle,
            width=80,
        ).grid(row=0, column=2, padx=(12, 0))

    def get(self) -> str:
        return self._entry.get()

    def clear(self) -> None:
        self._entry.delete(0, "end")

    def set_enabled(self, enabled: bool) -> None:
        self._entry.configure(state="normal" if enabled else "disabled")

    def _toggle(self) -> None:
        self._entry.configure(show="" if self._visible.get() else "*")


class TextArea(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(self, text="Texto oculto", anchor="w").grid(
            row=0, column=0, sticky="w"
        )
        self._counter = ctk.CTkLabel(self, text="", anchor="e")
        self._counter.grid(row=0, column=1, sticky="e")

        self._box = ctk.CTkTextbox(self, wrap="word")
        self._box.grid(row=1, column=0, columnspan=2, pady=(4, 0), sticky="nsew")
        self._box.bind("<KeyRelease>", self._update_counter)
        self._box.bind("<ButtonRelease>", self._update_counter)
        self._update_counter()

    def get(self) -> str:
        return self._box.get("1.0", "end-1c")

    def set(self, text: str) -> None:
        self._box.delete("1.0", "end")
        self._box.insert("1.0", text)
        self._update_counter()

    def clear(self) -> None:
        self.set("")

    def set_enabled(self, enabled: bool) -> None:
        self._box.configure(state="normal" if enabled else "disabled")

    def _update_counter(self, _event=None) -> None:
        self._counter.configure(text=f"{len(self.get())} / {MAX_TEXT_LENGTH}")


class StatusBar(ctk.CTkLabel):
    def __init__(self, master):
        super().__init__(master, text="", anchor="w")

    def show(self, message: str, level: str = "info") -> None:
        color = STATUS_COLORS.get(level, STATUS_COLORS["info"])
        self.configure(text=message, text_color=color)