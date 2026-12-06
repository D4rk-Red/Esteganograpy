class SteganoError(Exception):
    pass


class InvalidFileError(SteganoError):
    pass


class UnsupportedFormatError(SteganoError):
    pass


class FileTooLargeError(SteganoError):
    pass


class InvalidTextError(SteganoError):
    pass


class TextTooLongError(InvalidTextError):
    pass


class InvalidPasswordError(SteganoError):
    pass


class CorruptedFileError(SteganoError):
    pass


class DecryptionError(SteganoError):
    pass


class HandlerError(SteganoError):
    pass