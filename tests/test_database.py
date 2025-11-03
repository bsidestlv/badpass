"""Tests for database module."""

import unittest
import tempfile
import os
from badpass import database


class TestDatabase(unittest.TestCase):
    """Test database operations."""
    
    def setUp(self):
        """Set up temporary database file for each test."""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.db_path = self.temp_file.name
        
        # Initialize empty database
        initial_data = {
            'users': [],
            'passwords': []
        }
        database.save_database(self.db_path, initial_data)
    
    def tearDown(self):
        """Clean up temporary file."""
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)
    
    def test_load_save_database(self):
        """Test loading and saving database."""
        data = {
            'users': [{'username': 'test', 'encrypted_master_key': 'key123'}],
            'passwords': [{'name': 'Gmail', 'username': 'user@example.com'}]
        }
        
        database.save_database(self.db_path, data)
        loaded = database.load_database(self.db_path)
        
        self.assertEqual(loaded, data)
    
    def test_add_get_user(self):
        """Test adding and getting users."""
        data = database.load_database(self.db_path)
        
        database.add_user(data, 'alice', 'encrypted_key_123')
        database.save_database(self.db_path, data)
        
        user = database.get_user(data, 'alice')
        self.assertIsNotNone(user)
        self.assertEqual(user['username'], 'alice')
        self.assertEqual(user['encrypted_master_key'], 'encrypted_key_123')
        
        # Get non-existent user
        user = database.get_user(data, 'bob')
        self.assertIsNone(user)
    
    def test_add_user_duplicate(self):
        """Test that adding duplicate user raises error."""
        data = database.load_database(self.db_path)
        
        database.add_user(data, 'alice', 'key1')
        
        with self.assertRaises(ValueError):
            database.add_user(data, 'alice', 'key2')
    
    def test_add_get_password_entry(self):
        """Test adding and getting password entries."""
        data = database.load_database(self.db_path)
        
        entry = {
            'name': 'Gmail',
            'username': 'user@example.com',
            'encrypted_password': 'encrypted_pass_123',
            'notes': 'Personal email'
        }
        
        database.add_password_entry(data, entry)
        database.save_database(self.db_path, data)
        
        retrieved = database.get_password_entry(data, 'Gmail')
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved['name'], 'Gmail')
        self.assertEqual(retrieved['username'], 'user@example.com')
        
        # Get non-existent entry
        retrieved = database.get_password_entry(data, 'Facebook')
        self.assertIsNone(retrieved)
    
    def test_add_password_duplicate(self):
        """Test that adding duplicate password entry raises error."""
        data = database.load_database(self.db_path)
        
        entry1 = {'name': 'Gmail', 'username': 'user1', 'encrypted_password': 'pass1'}
        entry2 = {'name': 'Gmail', 'username': 'user2', 'encrypted_password': 'pass2'}
        
        database.add_password_entry(data, entry1)
        
        with self.assertRaises(ValueError):
            database.add_password_entry(data, entry2)
    
    def test_list_password_entries(self):
        """Test listing password entries."""
        data = database.load_database(self.db_path)
        
        entry1 = {'name': 'Gmail', 'username': 'user1', 'encrypted_password': 'pass1'}
        entry2 = {'name': 'Facebook', 'username': 'user2', 'encrypted_password': 'pass2'}
        
        database.add_password_entry(data, entry1)
        database.add_password_entry(data, entry2)
        
        names = database.list_password_entries(data)
        self.assertEqual(len(names), 2)
        self.assertIn('Gmail', names)
        self.assertIn('Facebook', names)
    
    def test_delete_password_entry(self):
        """Test deleting password entries."""
        data = database.load_database(self.db_path)
        
        entry = {'name': 'Gmail', 'username': 'user1', 'encrypted_password': 'pass1'}
        database.add_password_entry(data, entry)
        
        # Delete existing entry
        result = database.delete_password_entry(data, 'Gmail')
        self.assertTrue(result)
        
        # Verify deleted
        retrieved = database.get_password_entry(data, 'Gmail')
        self.assertIsNone(retrieved)
        
        # Try to delete non-existent entry
        result = database.delete_password_entry(data, 'Facebook')
        self.assertFalse(result)


if __name__ == '__main__':
    unittest.main()

