from pathlib import Path

from pypdf import PdfReader, PdfWriter
from pypdf.errors import PyPdfError

from core.exceptions import CorruptedFileError, InvalidFileError
from handlers.base import BaseHandler, decode_payload, encode_payload

META_KEY = "/StganoData"


class PdfHandler(BaseHandler):
    extensions = frozenset({".pdf"})

    def read(self, path: Path) -> bytes | None:
        reader = self._open(path)
        metadata = reader.metadata
        value = metadata.get(META_KEY) if metadata else None
        if not value:
            return None
        return decode_payload(str(value))

    def write(self, source: Path, destination: Path, payload: bytes) -> None:
        reader = self._open(source)
        try:
            with PdfWriter(clone_from=reader) as writer:
                writer.add_metadata({META_KEY: encode_payload(payload)})
                with destination.open("wb") as fh:
                    writer.write(fh)
        except PyPdfError as exc:
            raise CorruptedFileError("No se pudo procesar el PDF") from exc

    @staticmethod
    def _open(path: Path) -> PdfReader:
        try:
            reader = PdfReader(path)
        except PyPdfError as exc:
            raise CorruptedFileError("El PDF esta danado o no es valido") from exc
        if reader.is_encrypted:
            raise InvalidFileError("Los PDF protegidos con contrasena no se admiten")
        return reader