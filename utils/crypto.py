import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

from core.exceptions import CorruptedFileError, DecryptionError

VERSION = b"\x01"
SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32
TAG_SIZE = 16

SCRYPT_N = 2**15
SCRYPT_R = 8
SCRYPT_P = 1

HEADER_SIZE = len(VERSION) + SALT_SIZE + NONCE_SIZE


def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = Scrypt(salt=salt, length=KEY_SIZE, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P)
    return kdf.derive(password.encode("utf-8"))


def encrypt(text: str, password: str) -> bytes:
    salt = os.urandom(SALT_SIZE)
    nonce = os.urandom(NONCE_SIZE)
    key = _derive_key(password, salt)
    header = VERSION + salt + nonce
    ciphertext = AESGCM(key).encrypt(nonce, text.encode("utf-8"), header)
    return header + ciphertext


def decrypt(blob: bytes, password: str) -> str:
    if len(blob) < HEADER_SIZE + TAG_SIZE:
        raise CorruptedFileError("Los datos ocultos estan incompletos")

    if blob[: len(VERSION)] != VERSION:
        raise CorruptedFileError("Version de datos ocultos no soportada")

    header = blob[:HEADER_SIZE]
    salt = header[len(VERSION): len(VERSION) + SALT_SIZE]
    nonce = header[len(VERSION) + SALT_SIZE:]
    ciphertext = blob[HEADER_SIZE:]

    key = _derive_key(password, salt)
    try:
        plain = AESGCM(key).decrypt(nonce, ciphertext, header)
        return plain.decode("utf-8")
    except (InvalidTag, UnicodeDecodeError) as exc:
        raise DecryptionError(
            "Contrasena incorrecta o datos alterados"
        ) from exc