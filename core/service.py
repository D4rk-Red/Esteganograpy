import logging
from pathlib import Path

from config import MARKER
from core.exceptions import (
    CorruptedFileError,
    HandlerError,
    SteganoError,
)
from core.models import ReadResult, WriteResult
from handlers.registry import get_handler
from utils.crypto import decrypt, encrypt
from utils.validators import (
    validate_file_path,
    validate_password,
    validate_text,
)

logger = logging.getLogger(__name__)


class SteganoService:
    def read(self, path: str | Path, password: str) -> ReadResult:
        source = validate_file_path(path)
        password = validate_password(password)
        handler = get_handler(source)

        try:
            raw = handler.read(source)
        except SteganoError:
            raise
        except Exception as exc:
            logger.exception("Fallo al leer %s", source.name)
            raise HandlerError("No se pudo leer el archivo") from exc

        if raw is None or not raw.startswith(MARKER):
            logger.info("Sin texto oculto en %s", source.name)
            return ReadResult(path=source, has_hidden_text=False)

        blob = raw[len(MARKER):]
        if not blob:
            raise CorruptedFileError("Los datos ocultos estan vacios")

        text = decrypt(blob, password)
        logger.info("Texto leido de %s (%d caracteres)", source.name, len(text))
        return ReadResult(path=source, has_hidden_text=True, text=text)

    def write(
        self,
        path: str | Path,
        text: str,
        password: str,
        output: str | Path | None = None,
    ) -> WriteResult:
        source = validate_file_path(path)
        text = validate_text(text)
        password = validate_password(password)
        handler = get_handler(source)

        target = self._resolve_output(source, output)
        payload = MARKER + encrypt(text, password)
        tmp = target.with_name(f".{target.name}.tmp")

        try:
            handler.write(source, tmp, payload)
            tmp.replace(target)
        except SteganoError:
            raise
        except Exception as exc:
            logger.exception("Fallo al escribir %s", source.name)
            raise HandlerError("No se pudo escribir el archivo") from exc
        finally:
            tmp.unlink(missing_ok=True)

        logger.info("Texto oculto en %s (%d caracteres)", target.name, len(text))
        return WriteResult(source=source, output=target, chars_written=len(text))

    @staticmethod
    def _resolve_output(source: Path, output: str | Path | None) -> Path:
        if output is not None:
            target = Path(output).resolve()
            if target == source:
                raise HandlerError("El archivo de salida no puede ser el original")
            return target

        candidate = source.with_name(f"{source.stem}_stego{source.suffix}")
        counter = 1
        while candidate.exists():
            candidate = source.with_name(
                f"{source.stem}_stego_{counter}{source.suffix}"
            )
            counter += 1
        return candidate