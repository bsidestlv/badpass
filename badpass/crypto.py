"""Encryption and decryption functions for password management."""

import hashlib
import base64
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def derive_key(password: str) -> bytes:
    """Derive a 256-bit key from password using SHA256.
    
    Args:
        password: User's password string
        
    Returns:
        32-byte key derived from password
    """
    return hashlib.sha256(password.encode('utf-8')).digest()


def encrypt_master_key(master_key: bytes, user_key: bytes) -> str:
    """Encrypt master key with user's derived key using AES256-GCM.
    
    Args:
        master_key: The master key to encrypt (32 bytes)
        user_key: User's derived key from password (32 bytes)
        
    Returns:
        Base64-encoded encrypted master key with nonce
    """
    aesgcm = AESGCM(user_key)
    nonce = os.urandom(12)  # 96-bit nonce for GCM
    encrypted = aesgcm.encrypt(nonce, master_key, None)
    # Combine nonce and encrypted data
    combined = nonce + encrypted
    return base64.b64encode(combined).decode('utf-8')


def decrypt_master_key(encrypted_master_key: str, user_key: bytes) -> bytes:
    """Decrypt master key with user's derived key.
    
    Args:
        encrypted_master_key: Base64-encoded encrypted master key
        user_key: User's derived key from password (32 bytes)
        
    Returns:
        Decrypted master key (32 bytes)
        
    Raises:
        ValueError: If decryption fails (wrong password or corrupted data)
    """
    try:
        combined = base64.b64decode(encrypted_master_key.encode('utf-8'))
        nonce = combined[:12]
        encrypted = combined[12:]
        aesgcm = AESGCM(user_key)
        master_key = aesgcm.decrypt(nonce, encrypted, None)
        return master_key
    except Exception as e:
        raise ValueError(f"Failed to decrypt master key: {e}")


def encrypt_password(password: str, master_key: bytes) -> str:
    """Encrypt a password entry using the master key with AES256-GCM.
    
    Args:
        password: Plaintext password to encrypt
        master_key: Master key (32 bytes)
        
    Returns:
        Base64-encoded encrypted password with nonce
    """
    aesgcm = AESGCM(master_key)
    nonce = os.urandom(12)  # 96-bit nonce for GCM
    encrypted = aesgcm.encrypt(nonce, password.encode('utf-8'), None)
    # Combine nonce and encrypted data
    combined = nonce + encrypted
    return base64.b64encode(combined).decode('utf-8')


def decrypt_password(encrypted_password: str, master_key: bytes) -> str:
    """Decrypt a password entry using the master key.
    
    Args:
        encrypted_password: Base64-encoded encrypted password
        master_key: Master key (32 bytes)
        
    Returns:
        Decrypted password string
        
    Raises:
        ValueError: If decryption fails
    """
    try:
        combined = base64.b64decode(encrypted_password.encode('utf-8'))
        nonce = combined[:12]
        encrypted = combined[12:]
        aesgcm = AESGCM(master_key)
        password = aesgcm.decrypt(nonce, encrypted, None)
        return password.decode('utf-8')
    except Exception as e:
        raise ValueError(f"Failed to decrypt password: {e}")


def generate_master_key() -> bytes:
    """Generate a random 32-byte master key.
    
    Returns:
        32-byte random master key
    """
    return os.urandom(32)

