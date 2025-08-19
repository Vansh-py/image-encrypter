from cryptography.fernet import Fernet
import hashlib
import base64

def generate_key(password: str) -> bytes:
    """Derive encryption key from password"""
    return base64.urlsafe_b64encode(hashlib.sha256(password.encode()).digest())

def encrypt_message(message: str, password: str) -> bytes:
    """Encrypt message with appended hash using AES"""
    # Create message + hash
    msg_hash = hashlib.sha256(message.encode()).hexdigest()
    full_msg = f"{message}|||{msg_hash}"
    
    # Encrypt
    key = generate_key(password)
    fernet = Fernet(key)
    return fernet.encrypt(full_msg.encode())

def decrypt_message(encrypted: bytes, password: str) -> str:
    """Decrypt message and verify integrity"""
    key = generate_key(password)
    fernet = Fernet(key)
    full_msg = fernet.decrypt(encrypted).decode()
    
    # Verify hash
    message, _, msg_hash = full_msg.partition("|||")
    if hashlib.sha256(message.encode()).hexdigest() != msg_hash:
        raise ValueError("Message integrity compromised!")
    return message