"""Tests for crypto module."""

import unittest
from badpass import crypto


class TestCrypto(unittest.TestCase):
    """Test encryption and decryption functions."""
    
    def test_derive_key(self):
        """Test key derivation from password."""
        password = "test_password"
        key1 = crypto.derive_key(password)
        key2 = crypto.derive_key(password)
        
        # Should produce same key for same password
        self.assertEqual(key1, key2)
        # Should be 32 bytes (256 bits)
        self.assertEqual(len(key1), 32)
        
        # Different passwords should produce different keys
        key3 = crypto.derive_key("different_password")
        self.assertNotEqual(key1, key3)
    
    def test_master_key_encryption(self):
        """Test master key encryption and decryption."""
        master_key = crypto.generate_master_key()
        user_key = crypto.derive_key("user_password")
        
        # Encrypt master key
        encrypted = crypto.encrypt_master_key(master_key, user_key)
        
        # Should be base64 string
        self.assertIsInstance(encrypted, str)
        
        # Decrypt master key
        decrypted = crypto.decrypt_master_key(encrypted, user_key)
        
        # Should match original
        self.assertEqual(master_key, decrypted)
    
    def test_master_key_wrong_password(self):
        """Test that wrong password fails to decrypt."""
        master_key = crypto.generate_master_key()
        user_key = crypto.derive_key("correct_password")
        wrong_key = crypto.derive_key("wrong_password")
        
        encrypted = crypto.encrypt_master_key(master_key, user_key)
        
        # Should raise ValueError with wrong key
        with self.assertRaises(ValueError):
            crypto.decrypt_master_key(encrypted, wrong_key)
    
    def test_password_encryption(self):
        """Test password entry encryption and decryption."""
        password = "my_secret_password"
        master_key = crypto.generate_master_key()
        
        # Encrypt password
        encrypted = crypto.encrypt_password(password, master_key)
        
        # Should be base64 string
        self.assertIsInstance(encrypted, str)
        
        # Decrypt password
        decrypted = crypto.decrypt_password(encrypted, master_key)
        
        # Should match original
        self.assertEqual(password, decrypted)
    
    def test_password_wrong_master_key(self):
        """Test that wrong master key fails to decrypt."""
        password = "my_secret_password"
        master_key = crypto.generate_master_key()
        wrong_master_key = crypto.generate_master_key()
        
        encrypted = crypto.encrypt_password(password, master_key)
        
        # Should raise ValueError with wrong master key
        with self.assertRaises(ValueError):
            crypto.decrypt_password(encrypted, wrong_master_key)
    
    def test_generate_master_key(self):
        """Test master key generation."""
        key1 = crypto.generate_master_key()
        key2 = crypto.generate_master_key()
        
        # Should be 32 bytes
        self.assertEqual(len(key1), 32)
        self.assertEqual(len(key2), 32)
        
        # Should be different (random)
        self.assertNotEqual(key1, key2)


if __name__ == '__main__':
    unittest.main()

