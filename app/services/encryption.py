
import os

from dotenv import load_dotenv
from cryptography.fernet import Fernet, InvalidToken

load_dotenv()

FERNET_KEY = os.getenv("FERNET_KEY")

if not FERNET_KEY:
    raise RuntimeError("FERNET_KEY is missing from .env")

fernet = Fernet(FERNET_KEY.encode())


def encrypt_data(value: str) -> str:
    """Encrypt sensitive data before storing it."""
    if not value:
        return value

    encrypted_value = fernet.encrypt(value.encode())
    return encrypted_value.decode()


def decrypt_data(encrypted_value: str) -> str:
    """Decrypt sensitive data when retrieving it."""
    if not encrypted_value:
        return encrypted_value

    try:
        decrypted_value = fernet.decrypt(
            encrypted_value.encode()
        )
        return decrypted_value.decode()
    except InvalidToken:
        raise ValueError("Unable to decrypt the stored data.")
