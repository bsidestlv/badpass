"""Tests for CLI module."""

import unittest
import tempfile
import os
import json
from unittest.mock import patch, MagicMock
from badpass import cli
from badpass import crypto
from badpass import database
from badpass import utils


class TestCLI(unittest.TestCase):
    """Test CLI commands."""
    
    def setUp(self):
        """Set up test environment."""
        self.temp_dir = tempfile.mkdtemp()
        self.old_cwd = os.getcwd()
        os.chdir(self.temp_dir)
    
    def tearDown(self):
        """Clean up test environment."""
        os.chdir(self.old_cwd)
        import shutil
        shutil.rmtree(self.temp_dir)
    
    @patch('badpass.git_ops.check_repo_status')
    @patch('badpass.git_ops.init_repo')
    def test_init_command(self, mock_init, mock_check):
        """Test init command."""
        mock_check.return_value = False
        
        args = MagicMock()
        args.repo_url = None
        
        cli.cmd_init(args)
        
        # Use actual working directory (may have /private prefix on macOS)
        actual_path = os.getcwd()
        mock_init.assert_called_once_with(None, actual_path)
    
    @patch('badpass.git_ops.check_repo_status')
    @patch('badpass.git_ops.init_repo')
    def test_init_with_repo_url(self, mock_init, mock_check):
        """Test init command with repository URL."""
        mock_check.return_value = False
        
        args = MagicMock()
        args.repo_url = 'https://github.com/user/repo.git'
        
        cli.cmd_init(args)
        
        # Use actual working directory (may have /private prefix on macOS)
        actual_path = os.getcwd()
        mock_init.assert_called_once_with('https://github.com/user/repo.git', actual_path)
    
    @patch('badpass.git_ops.check_repo_status')
    @patch('getpass.getpass')
    @patch('builtins.input')
    def test_add_user_first_user(self, mock_input, mock_getpass, mock_check):
        """Test adding first user."""
        mock_check.return_value = False
        
        # Create database file
        db_path = os.path.join(self.temp_dir, 'passwords.json')
        utils.ensure_db_exists(db_path)
        
        args = MagicMock()
        args.username = 'alice'
        
        mock_getpass.side_effect = ['password123', 'password123']
        
        cli.cmd_add_user(args)
        
        # Verify user was added
        data = database.load_database(db_path)
        user = database.get_user(data, 'alice')
        self.assertIsNotNone(user)
        self.assertIsNotNone(user['encrypted_master_key'])
    
    @patch('badpass.git_ops.check_repo_status')
    @patch('badpass.git_ops.push_changes')
    @patch('getpass.getpass')
    @patch('getpass.getuser')
    @patch('builtins.input')
    def test_add_password_entry(self, mock_input, mock_getuser, mock_getpass, mock_push, mock_check):
        """Test adding password entry."""
        mock_check.return_value = True
        mock_push.return_value = None
        mock_getuser.return_value = 'alice'  # Return the username we created
        mock_input.return_value = ''  # Use default username
        
        # Create database with user
        db_path = os.path.join(self.temp_dir, 'passwords.json')
        data = {
            'users': [],
            'passwords': []
        }
        
        # Add user first
        master_key = crypto.generate_master_key()
        user_key = crypto.derive_key('password123')
        encrypted_master_key = crypto.encrypt_master_key(master_key, user_key)
        database.add_user(data, 'alice', encrypted_master_key)
        database.save_database(db_path, data)
        
        args = MagicMock()
        args.name = 'Gmail'
        args.username_entry = 'user@example.com'
        args.password = 'mypassword'
        args.notes = None
        
        mock_getpass.side_effect = ['password123']  # User password
        
        cli.cmd_add_password(args)
        
        # Verify password was added
        data = database.load_database(db_path)
        entry = database.get_password_entry(data, 'Gmail')
        self.assertIsNotNone(entry)
        self.assertEqual(entry['username'], 'user@example.com')
        
        # Verify password can be decrypted
        master_key = utils.get_master_key('alice', 'password123', db_path)
        decrypted = crypto.decrypt_password(entry['encrypted_password'], master_key)
        self.assertEqual(decrypted, 'mypassword')
    
    @patch('badpass.git_ops.check_repo_status')
    @patch('getpass.getpass')
    @patch('builtins.input')
    def test_list_passwords(self, mock_input, mock_getpass, mock_check):
        """Test listing passwords."""
        mock_check.return_value = False
        
        # Create database with password entries
        db_path = os.path.join(self.temp_dir, 'passwords.json')
        data = {
            'users': [],
            'passwords': [
                {'name': 'Gmail', 'username': 'user1', 'encrypted_password': 'pass1'},
                {'name': 'Facebook', 'username': 'user2', 'encrypted_password': 'pass2'}
            ]
        }
        database.save_database(db_path, data)
        
        args = MagicMock()
        
        with patch('builtins.print') as mock_print:
            cli.cmd_list_passwords(args)
            # Verify print was called (would need to check output)
            self.assertTrue(mock_print.called)


if __name__ == '__main__':
    unittest.main()

