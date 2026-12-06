from pathlib import Path

from core.exceptions import UnsupportedFormatError
from handlers.base import BaseHandler
from handlers.docx_handler import DocxHandler
from handlers.pdf_handler import PdfHandler

_HANDLERS: dict[str, BaseHandler] = {}


def register(handler: BaseHandler) -> None:
    for extension in handler.extensions:
        _HANDLERS[extension.lower()] = handler


def get_handler(path: str | Path) -> BaseHandler:
    extension = Path(path).suffix.lower()
    handler = _HANDLERS.get(extension)
    if handler is None:
        raise UnsupportedFormatError(
            f"Formato no soportado: {extension or 'sin extension'}"
        )
    return handler


def supported_extensions() -> frozenset[str]:
    return frozenset(_HANDLERS)


register(PdfHandler())
register(DocxHandler())