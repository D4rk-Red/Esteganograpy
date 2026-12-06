from pathlib import Path

from config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_BYTES, MAX_TEXT_LENGTH
from core.exceptions import (
    FileTooLargeError,
    InvalidFileError,
    InvalidPasswordError,
    InvalidTextError,
    TextTooLongError,
    UnsupportedFormatError,
)

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 256


def validate_file_path(path: str | Path) -> Path:
    if not isinstance(path, (str, Path)) or not str(path).strip():
        raise InvalidFileError("Ruta de archivo no valida")

    try:
        resolved = Path(path).expanduser().resolve(strict=True)
        is_file = resolved.is_file()
        size = resolved.stat().st_size if is_file else 0
    except (OSError, ValueError, RuntimeError) as exc:
        raise InvalidFileError("El archivo no existe o no es accesible") from exc

    if not is_file:
        raise InvalidFileError("La ruta no corresponde a un archivo")

    if resolved.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise UnsupportedFormatError(
            f"Formato no soportado: {resolved.suffix or 'sin extension'}"
        )

    if size == 0:
        raise InvalidFileError("El archivo esta vacio")

    if size > MAX_FILE_SIZE_BYTES:
        limit_mb = MAX_FILE_SIZE_BYTES // (1024 * 1024)
        raise FileTooLargeError(f"El archivo supera el limite de {limit_mb} MB")

    return resolved


def validate_text(text: str) -> str:
    if not isinstance(text, str):
        raise InvalidTextError("El texto no es valido")

    if not text.strip():
        raise InvalidTextError("El texto no puede estar vacio")

    if len(text) > MAX_TEXT_LENGTH:
        raise TextTooLongError(
            f"El texto supera el limite de {MAX_TEXT_LENGTH} caracteres"
        )

    return text


def validate_password(password: str) -> str:
    if not isinstance(password, str):
        raise InvalidPasswordError("La contrasena no es valida")

    if len(password) < MIN_PASSWORD_LENGTH:
        raise InvalidPasswordError(
            f"La contrasena debe tener al menos {MIN_PASSWORD_LENGTH} caracteres"
        )

    if len(password) > MAX_PASSWORD_LENGTH:
        raise InvalidPasswordError(
            f"La contrasena no puede superar {MAX_PASSWORD_LENGTH} caracteres"
        )

    return password