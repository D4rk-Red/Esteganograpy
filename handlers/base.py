import base64
import binascii
from abc import ABC, abstractmethod
from pathlib import Path

from core.exceptions import CorruptedFileError


class BaseHandler(ABC):
    extensions: frozenset[str] = frozenset()

    @abstractmethod
    def read(self, path: Path) -> bytes | None:
        """Devuelve los bytes ocultos o None si el archivo no tiene datos."""

    @abstractmethod
    def write(self, source: Path, destination: Path, payload: bytes) -> None:
        """Escribe en destination una copia de source con payload incrustado."""


def encode_payload(payload: bytes) -> str:
    return base64.b64encode(payload).decode("ascii")


def decode_payload(value: str) -> bytes:
    try:
        return base64.b64decode(value.strip(), validate=True)
    except (binascii.Error, ValueError) as exc:
        raise CorruptedFileError("Los datos ocultos estan danados") from exc