import logging
import queue
import threading
from pathlib import Path
from typing import Any, Callable

import customtkinter as ctk

from core.exceptions import SteganoError
from core.models import ReadResult, WriteResult
from core.service import SteganoService
from gui.widgets import FileSelector, PasswordField, StatusBar, TextArea

logger = logging.getLogger(__name__)

POLL_MS = 100


class MainView(ctk.CTkFrame):
    def __init__(self, master, service: SteganoService):
        super().__init__(master, fg_color="transparent")
        self._service = service
        self._busy = False
        self._results: queue.Queue = queue.Queue()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._selector = FileSelector(self, on_change=self._on_file_changed)
        self._selector.grid(row=0, column=0, sticky="ew")

        self._password = PasswordField(self)
        self._password.grid(row=1, column=0, pady=12, sticky="ew")

        self._text = TextArea(self)
        self._text.grid(row=2, column=0, sticky="nsew")

        self._buttons = ctk.CTkFrame(self, fg_color="transparent")
        self._buttons.grid(row=3, column=0, pady=12, sticky="ew")
        self._buttons.grid_columnconfigure((0, 1, 2), weight=1)

        self._read_btn = ctk.CTkButton(
            self._buttons, text="Leer texto oculto", command=self._on_read
        )
        self._read_btn.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        self._write_btn = ctk.CTkButton(
            self._buttons, text="Ocultar texto", command=self._on_write
        )
        self._write_btn.grid(row=0, column=1, padx=6, sticky="ew")

        self._clear_btn = ctk.CTkButton(
            self._buttons,
            text="Limpiar",
            fg_color="gray40",
            hover_color="gray30",
            command=self._on_clear,
        )
        self._clear_btn.grid(row=0, column=2, padx=(6, 0), sticky="ew")

        self._status = StatusBar(self)
        self._status.grid(row=4, column=0, sticky="ew")

    def _on_file_changed(self, path: Path) -> None:
        self._password.clear()
        self._text.clear()
        self._status.show(f"Archivo cargado: {path.name}")

    def _on_clear(self) -> None:
        if self._busy:
            return
        self._password.clear()
        self._text.clear()
        self._status.show("")

    def _on_read(self) -> None:
        path = self._require_file()
        if path is None:
            return
        password = self._password.get()
        self._run(
            lambda: self._service.read(path, password),
            self._handle_read,
        )

    def _on_write(self) -> None:
        path = self._require_file()
        if path is None:
            return
        text = self._text.get()
        password = self._password.get()
        self._run(
            lambda: self._service.write(path, text, password),
            self._handle_write,
        )

    def _require_file(self) -> Path | None:
        if self._busy:
            return None
        path = self._selector.path
        if path is None:
            self._status.show("Selecciona un archivo primero", "error")
        return path

    def _handle_read(self, result: ReadResult) -> None:
        if not result.has_hidden_text:
            self._status.show("El archivo no contiene texto oculto", "info")
            return
        self._text.set(result.text)
        self._status.show("Texto leido correctamente", "ok")

    def _handle_write(self, result: WriteResult) -> None:
        self._status.show(f"Guardado en {result.output.name}", "ok")

    def _run(self, task: Callable[[], Any], on_success: Callable[[Any], None]) -> None:
        self._set_busy(True)
        self._status.show("Procesando...", "info")

        def worker() -> None:
            try:
                self._results.put((on_success, task(), None))
            except SteganoError as exc:
                self._results.put((on_success, None, str(exc)))
            except Exception:
                logger.exception("Error inesperado en la interfaz")
                self._results.put((on_success, None, "Ocurrio un error inesperado"))

        threading.Thread(target=worker, daemon=True).start()
        self.after(POLL_MS, self._poll)

    def _poll(self) -> None:
        if not self.winfo_exists():
            return
        try:
            on_success, result, error = self._results.get_nowait()
        except queue.Empty:
            self.after(POLL_MS, self._poll)
            return

        self._set_busy(False)
        if error is not None:
            self._status.show(error, "error")
            return
        on_success(result)

    def _set_busy(self, busy: bool) -> None:
        self._busy = busy
        state = "disabled" if busy else "normal"
        for button in (self._read_btn, self._write_btn, self._clear_btn):
            button.configure(state=state)
        self._selector.set_enabled(not busy)
        self._password.set_enabled(not busy)
        self._text.set_enabled(not busy)