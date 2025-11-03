"""Database operations for JSON file storage."""

import json
import os
from typing import Dict, List, Optional


def load_database(file_path: str) -> Dict:
    """Load database from JSON file.
    
    Args:
        file_path: Path to the JSON database file
        
    Returns:
        Database dictionary with 'users' and 'passwords' keys
        
    Raises:
        FileNotFoundError: If database file doesn't exist
        json.JSONDecodeError: If file contains invalid JSON
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Database file not found: {file_path}")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Ensure required keys exist
    if 'users' not in data:
        data['users'] = []
    if 'passwords' not in data:
        data['passwords'] = []
    
    return data


def save_database(file_path: str, data: Dict) -> None:
    """Save database to JSON file.
    
    Args:
        file_path: Path to the JSON database file
        data: Database dictionary to save
    """
    # Ensure directory exists
    os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else '.', exist_ok=True)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def add_user(data: Dict, username: str, encrypted_master_key: str) -> None:
    """Add a new user to the database.
    
    Args:
        data: Database dictionary
        username: Username to add
        encrypted_master_key: Encrypted master key for this user
        
    Raises:
        ValueError: If username already exists
    """
    # Check if user already exists
    if any(user.get('username') == username for user in data['users']):
        raise ValueError(f"User '{username}' already exists")
    
    data['users'].append({
        'username': username,
        'encrypted_master_key': encrypted_master_key
    })


def get_user(data: Dict, username: str) -> Optional[Dict]:
    """Get user from database by username.
    
    Args:
        data: Database dictionary
        username: Username to look up
        
    Returns:
        User dictionary or None if not found
    """
    for user in data['users']:
        if user.get('username') == username:
            return user
    return None


def add_password_entry(data: Dict, entry: Dict) -> None:
    """Add a password entry to the database.
    
    Args:
        data: Database dictionary
        entry: Password entry dictionary with 'name', 'username', 'encrypted_password', 'notes'
        
    Raises:
        ValueError: If password entry with same name already exists
    """
    # Check if entry with same name already exists
    if any(p.get('name') == entry.get('name') for p in data['passwords']):
        raise ValueError(f"Password entry '{entry.get('name')}' already exists")
    
    data['passwords'].append(entry)


def get_password_entry(data: Dict, name: str) -> Optional[Dict]:
    """Get password entry from database by name.
    
    Args:
        data: Database dictionary
        name: Name of the password entry
        
    Returns:
        Password entry dictionary or None if not found
    """
    for entry in data['passwords']:
        if entry.get('name') == name:
            return entry
    return None


def list_password_entries(data: Dict) -> List[str]:
    """List all password entry names.
    
    Args:
        data: Database dictionary
        
    Returns:
        List of password entry names
    """
    return [entry.get('name') for entry in data['passwords'] if entry.get('name')]


def delete_password_entry(data: Dict, name: str) -> bool:
    """Delete a password entry from the database.
    
    Args:
        data: Database dictionary
        name: Name of the password entry to delete
        
    Returns:
        True if entry was deleted, False if not found
    """
    for i, entry in enumerate(data['passwords']):
        if entry.get('name') == name:
            del data['passwords'][i]
            return True
    return False

