from pathlib import Path
from typing import Final

BASE_DIR: Final[Path] = Path(__file__).resolve().parent

APP_NAME: Final[str] = "Stegano App"
APP_VERSION: Final[str] = "0.1.0"

ALLOWED_EXTENSIONS: Final[frozenset[str]] = frozenset({".pdf", ".docx"})

MAX_FILE_SIZE_BYTES: Final[int] = 20 * 1024 * 1024
MAX_TEXT_LENGTH: Final[int] = 10_000

MARKER: Final[bytes] = b"STGN1"

LOG_DIR: Final[Path] = BASE_DIR / "logs"
LOG_FILE: Final[Path] = LOG_DIR / "app.log"
LOG_LEVEL: Final[str] = "INFO"
LOG_MAX_BYTES: Final[int] = 1_000_000
LOG_BACKUP_COUNT: Final[int] = 3

APPEARANCE_MODE: Final[str] = "dark"
COLOR_THEME: Final[str] = "blue"
WINDOW_TITLE: Final[str] = f"{APP_NAME} {APP_VERSION}"
WINDOW_SIZE: Final[str] = "800x600"
WINDOW_MIN_SIZE: Final[tuple[int, int]] = (640, 480)