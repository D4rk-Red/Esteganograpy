import sys

from gui.app import App
from utils.logger import setup_logger


def main() -> int:
    logger = setup_logger()
    try:
        app = App()
        app.mainloop()
    except Exception:
        logger.exception("Error fatal en la aplicacion")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())