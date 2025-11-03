"""Helper functions for password manager operations."""

import os
from badpass import crypto
from badpass import database


def get_master_key(username: str, password: str, db_path: str) -> bytes:
    """Authenticate user and retrieve master key.
    
    Args:
        username: Username
        password: User's password
        db_path: Path to database file
        
    Returns:
        Master key bytes
        
    Raises:
        FileNotFoundError: If database file doesn't exist
        ValueError: If user not found or authentication fails
    """
    # Load database
    data = database.load_database(db_path)
    
    # Get user
    user = database.get_user(data, username)
    if not user:
        raise ValueError(f"User '{username}' not found")
    
    # Derive user key from password
    user_key = crypto.derive_key(password)
    
    # Decrypt master key
    encrypted_master_key = user.get('encrypted_master_key')
    if not encrypted_master_key:
        raise ValueError(f"User '{username}' has no encrypted master key")
    
    try:
        master_key = crypto.decrypt_master_key(encrypted_master_key, user_key)
        return master_key
    except ValueError as e:
        raise ValueError(f"Authentication failed: {e}")


def ensure_db_exists(db_path: str) -> None:
    """Create database file with empty structure if it doesn't exist.
    
    Args:
        db_path: Path to database file
    """
    if not os.path.exists(db_path):
        initial_data = {
            'users': [],
            'passwords': []
        }
        database.save_database(db_path, initial_data)

